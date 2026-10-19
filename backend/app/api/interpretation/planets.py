from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.api.dependencies import require_user
from app.core.database import get_db
from app.models.database import User
from app.services import ai_access, saved_interpretations


router = APIRouter()

SAVED_VERSION = "v1"  # troque para invalidar os textos salvos quando o prompt mudar
SAVED_LANGUAGE = "pt"  # estas rotas só escrevem em português


class PlanetInterpretationRequest(BaseModel):
    planet: str
    sign: str
    house: Optional[int] = None
    sunSign: Optional[str] = None
    moonSign: Optional[str] = None
    ascendant: Optional[str] = None
    userName: Optional[str] = None
    regenerate: bool = False  # true = o usuário pediu para atualizar: gera de novo e substitui o texto salvo


class ChartRulerInterpretationRequest(BaseModel):
    ascendant: str
    ruler: str
    rulerSign: str
    rulerHouse: int
    regenerate: bool = False


@router.post("/interpretation/planet")
async def get_planet_interpretation(
    request: PlanetInterpretationRequest,
    authorization: Optional[str] = Header(None),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        from app.services.ai_provider_service import get_ai_provider

        # Cada planeta fica guardado no banco até o dado mudar ou o usuário atualizar
        saved_kind = f"planet_{request.planet}"[:40]
        saved_hash = saved_interpretations.input_hash([SAVED_VERSION, request.planet, request.sign, request.house])
        if not request.regenerate:
            row = saved_interpretations.current(db, user.id, saved_kind, SAVED_LANGUAGE, saved_hash)
            if row:
                return {"interpretation": row.texto, "generated_by": row.generated_by or "", "saved": True,
                        "updated_at": saved_interpretations.saved_at(row)}

        provider = get_ai_provider(use_cache=not request.regenerate)
        
        if not provider:
            return {
                "interpretation": f"Interpretação básica: {request.planet} em {request.sign}" + (f" na Casa {request.house}" if request.house else ""),
                "generated_by": "none"
            }
        
        provider_name = provider.get_provider_name()
        print(f"[TEST] Gerando com {provider_name} para {request.planet} em {request.sign}")
        
        system_prompt = "Você é um astrólogo experiente."
        user_prompt = f"Explique o que significa ter {request.planet} em {request.sign}{f' na Casa {request.house}' if request.house else ''} no mapa astral."
        
        print(f"[PLANET API] Gerando com {provider_name} ({provider.model_name})")

        ai_access.ensure_generation()
        interpretation = provider.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=3000  # Tokens suficientes para texto completo e profissional
        )

        saved = None
        if interpretation and interpretation.strip():
            saved = saved_interpretations.save(db, user.id, saved_kind, SAVED_LANGUAGE, saved_hash, interpretation, provider_name)

        return {
            "interpretation": interpretation,
            "generated_by": provider_name,
            "model_used": provider.model_name,
            "saved": saved is not None,
            "updated_at": saved_interpretations.saved_at(saved) if saved else None,
        }
        
    except HTTPException:
        raise  # 402 de cota esgotada e afins seguem como estão
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro: {str(e)}"
        )


@router.post("/interpretation/chart-ruler")
async def get_chart_ruler_interpretation(
    request: ChartRulerInterpretationRequest,
    authorization: Optional[str] = Header(None),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """
    Obtém interpretação do regente do mapa usando RAG + IA.
    
    Body:
    {
        "ascendant": "Aquário",
        "ruler": "Urano",
        "rulerSign": "Escorpião",
        "rulerHouse": 3
    }
    """
    try:
        from app.services.ai_provider_service import get_ai_provider
        from app.services.rag_service_fastembed import get_rag_service
        
        provider = get_ai_provider(use_cache=not request.regenerate)
        if not provider:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Serviço de IA não disponível"
            )
        
        ascendant = request.ascendant
        ruler = request.ruler
        ruler_sign = request.rulerSign
        ruler_house = request.rulerHouse
        
        if not ascendant or not ruler:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ascendente e regente são obrigatórios"
            )
        
        saved_hash = saved_interpretations.input_hash([SAVED_VERSION, ascendant, ruler, ruler_sign, ruler_house])
        if not request.regenerate:
            row = saved_interpretations.current(db, user.id, "chart_ruler", SAVED_LANGUAGE, saved_hash)
            if row:
                return {"interpretation": row.texto, "sources": [], "query_used": "", "generated_by": row.generated_by or "",
                        "saved": True, "updated_at": saved_interpretations.saved_at(row)}

        # Buscar contexto do RAG
        rag_service = get_rag_service()
        context_text = ""
        sources = []
        
        if rag_service:
            try:
                queries = [
                    f"regente do mapa {ruler} ascendente {ascendant} importância significado",
                    f"{ruler} como regente do mapa astral personalidade energia vital",
                    f"planeta regente {ruler} influência comportamento características",
                ]
                if ruler_sign:
                    queries.append(f"{ruler} em {ruler_sign} regente do mapa interpretação")
                if ruler_house:
                    queries.append(f"{ruler} casa {ruler_house} regente do mapa significado")
                
                all_results = []
                for q in queries:
                    try:
                        results = rag_service.search(q, top_k=6, expand_query=True)
                        all_results.extend(results)
                    except Exception as e:
                        print(f"[WARNING] Erro ao buscar com query '{q}': {e}")
                
                # Remover duplicatas
                seen_texts = set()
                unique_results = []
                for result in sorted(all_results, key=lambda x: x.get('score', 0), reverse=True):
                    text_key = result.get('text', '')[:100]
                    if text_key not in seen_texts:
                        seen_texts.add(text_key)
                        unique_results.append(result)
                        if len(unique_results) >= 12:
                            break
                
                if unique_results:
                    context_text = "\n\n".join([
                        f"--- Documento {i+1} (Fonte: {doc.get('source', 'N/A')}, Página {doc.get('page', 'N/A')}) ---\n{doc.get('text', '')}"
                        for i, doc in enumerate(unique_results[:12])
                    ])
                    sources = [
                        {
                            'source': r.get('source', 'N/A'),
                            'page': r.get('page', 'N/A'),
                            'relevance': r.get('score', 0)
                        }
                        for r in unique_results[:10]
                    ]
            except Exception as e:
                print(f"[WARNING] Erro ao buscar no RAG: {e}")
        
        # Limitar contexto
        context_limit = min(len(context_text), 4000) if context_text else 0
        context_snippet = context_text[:context_limit] if context_text else "Informações astrológicas gerais sobre regentes do mapa astral."
        
        # Gerar interpretação com IA
        system_prompt = """Você é um astrólogo experiente especializado em interpretação de regentes do mapa astral.
Sua função é criar interpretações profundas, didáticas e detalhadas sobre o planeta regente do mapa.

REGRAS:
- Use APENAS o regente fornecido nos dados (já calculado)
- Escreva NO MÍNIMO 2 parágrafos completos e densos (mínimo 300 palavras)
- Use estrutura didática com títulos em negrito quando apropriado
- Explique termos astrológicos de forma simples
- Foque na importância do regente para autoconhecimento e desenvolvimento pessoal
- Seja específico e detalhado, evitando generalidades"""
        
        user_prompt = f"""REGENTE DO MAPA ASTRAL:

Ascendente: {ascendant}
Planeta Regente: {ruler}
Regente em: {ruler_sign or 'não informado'}
Regente na Casa: {ruler_house or 'não informado'}

CONTEXTO ASTROLÓGICO DE REFERÊNCIA:
{context_snippet}

---

Crie uma interpretação COMPLETA, DETALHADA e EXTENSA sobre o regente do mapa astral. A interpretação DEVE ter NO MÍNIMO 2 parágrafos completos e densos (mínimo 300 palavras no total).

Estruture explicando:
1. O que significa ter {ruler} como regente do mapa (pelo menos 1 parágrafo completo, mínimo 150 palavras)
2. Como {ruler} influencia a personalidade, energia vital e comportamento (pelo menos 1 parágrafo completo, mínimo 150 palavras)
3. A importância do regente para o autoconhecimento e desenvolvimento pessoal
4. Como o regente revela forças naturais e áreas de atenção

Formate a resposta de forma didática, usando quebras de linha e estruturação adequada."""
        
        ai_access.ensure_generation()
        interpretation = provider.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=3000
        )

        saved = None
        if interpretation and interpretation.strip():
            saved = saved_interpretations.save(db, user.id, "chart_ruler", SAVED_LANGUAGE, saved_hash,
                                               interpretation.strip(), provider.get_provider_name())

        return {
            "interpretation": interpretation.strip(),
            "sources": sources,
            "query_used": f"regente do mapa {ruler} (múltiplas queries, {len(sources)} documentos)",
            "generated_by": provider.get_provider_name(),
            "saved": saved is not None,
            "updated_at": saved_interpretations.saved_at(saved) if saved else None,
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao gerar interpretação do regente: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar interpretação do regente: {str(e)}"
        )
