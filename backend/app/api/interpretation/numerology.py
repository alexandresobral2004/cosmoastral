from datetime import datetime
from app.services.paywall import ensure_access
from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Any, Dict, List, Optional
from app.api.dependencies import llm_access
from app.api.interpretation.solar_return import SourceItem
from app.core.database import get_db
from app.models.database import BirthChart


router = APIRouter()


# ============================================================================
# NUMEROLOGIA - Endpoints
# ============================================================================

class NumerologyMapResponse(BaseModel):
    """Response com mapa numerológico completo."""
    full_name: str
    birth_date: str
    life_path: Dict[str, Any]
    destiny: Dict[str, Any]
    soul: Dict[str, Any]
    personality: Dict[str, Any]
    birthday: Dict[str, Any]
    maturity: Dict[str, Any]
    pinnacles: List[Dict[str, Any]]
    challenges: List[Dict[str, Any]]
    personal_year: Dict[str, Any]
    birth_grid: Dict[str, Any]
    life_cycle: Dict[str, Any]
    karmic_debts: List[int]



class NumerologyInterpretationRequest(BaseModel):
    """Request para interpretação numerológica."""
    language: Optional[str] = 'pt'



class NumerologyInterpretationResponse(BaseModel):
    """Response com interpretação numerológica completa."""
    interpretation: str
    sources: List[SourceItem]
    query_used: str
    generated_by: Optional[str] = None



class BirthGridQuantitiesRequest(BaseModel):
    """Request para interpretação das quantidades na grade de nascimento."""
    grid: Dict[int, int]  # {número: quantidade}
    language: Optional[str] = 'pt'



class BirthGridQuantitiesResponse(BaseModel):
    """Response com interpretação das quantidades na grade."""
    explanation: str
    sources: List[SourceItem]
    query_used: str



def _user_and_chart(authorization: Optional[str], db: Session):
    """Usuário autenticado, nome e data de nascimento do mapa principal (base dos endpoints do relatório)."""
    from datetime import date as date_cls
    from app.api.auth import get_current_user

    user = get_current_user(authorization, db)
    if user:
        ensure_access(user)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autenticado")

    birth_chart = db.query(BirthChart).filter(
        BirthChart.user_id == user.id,
        BirthChart.is_primary == True
    ).first()
    if not birth_chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mapa astral não encontrado. Complete o onboarding primeiro."
        )

    birth_date = birth_chart.birth_date
    if isinstance(birth_date, date_cls) and not isinstance(birth_date, datetime):
        birth_date = datetime.combine(birth_date, datetime.min.time())
    elif isinstance(birth_date, str):
        birth_date = datetime.fromisoformat(birth_date.replace("Z", "+00:00")[:19])
    return user, birth_chart.name, birth_date


def _user_and_report(authorization: Optional[str], db: Session):
    """Usuário autenticado e o relatório numerológico dele (compartilhado pelos endpoints do relatório)."""
    from app.services.numerology_report import build_report

    user, name, birth_date = _user_and_chart(authorization, db)
    return user, build_report(name, birth_date)


def _report_for_user(authorization: Optional[str], db: Session) -> Dict[str, Any]:
    return _user_and_report(authorization, db)[1]


@router.get("/numerology/report")
async def get_numerology_report(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Relatório numerológico detalhado (passado, presente e futuro) do usuário autenticado,
    montado só com sínteses da obra citada em cada trecho (sem geração por IA).
    """
    try:
        return _report_for_user(authorization, db)
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Erro ao montar relatório numerológico: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao montar o relatório numerológico"
        )


def _story_state(user_id: int, report: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """Partes da história: o que está salvo, o que está desatualizado e o que ainda não foi escrito."""
    import json
    from app.models.database import NumerologyPart
    from app.services import numerology_ai as ai

    rows = {r.part: r for r in db.query(NumerologyPart).filter(NumerologyPart.user_id == user_id)}
    current = ai.hashes(report)
    partes = []
    for part in ai.PARTS:
        row = rows.get(part.id)
        item = {"id": part.id, "titulo": part.titulo, "proposito": part.proposito, "secao": part.secao, "estado": "ausente"}
        if row:
            dados = json.loads(row.dados)
            item.update(
                estado="pronta" if row.input_hash == current[part.id] else "desatualizada",
                texto=row.texto, descartados=dados["descartados"], verificado_por_jev=dados["verificado_por_jev"],
                fontes=dados["fontes"], gerado_por=dados.get("gerado_por"),
            )
        partes.append(item)
    return {"partes": partes, "completa": all(p["estado"] == "pronta" for p in partes)}


@router.get("/numerology/report/story")
async def get_numerology_story(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """História do mapa já salva (sem gerar nada): o que está pronto, desatualizado ou ausente."""
    user, report = _user_and_report(authorization, db)
    return _story_state(user.id, report, db)


@router.post("/numerology/report/story", dependencies=[Depends(llm_access())])
async def generate_numerology_story(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Escreve, por demanda, só as partes ausentes ou desatualizadas da história do mapa (cada uma com o seu prompt,
    sabendo o que as anteriores já contaram), valida cada parágrafo contra as fontes citadas e guarda no banco.
    Partes já prontas não são geradas de novo.
    """
    import json
    from app.models.database import NumerologyPart
    from app.services import jev_service
    from app.services import numerology_ai as ai
    from app.services.ai_provider_service import get_maps_ai_provider, reserve_model_for

    user, report = _user_and_report(authorization, db)
    try:
        rows = {r.part: r for r in db.query(NumerologyPart).filter(NumerologyPart.user_id == user.id)}
        saved = {k: {"input_hash": r.input_hash, "texto": r.texto, "fontes_chaves": json.loads(r.dados)["fontes_chaves"]}
                 for k, r in rows.items()}
        if any(p["estado"] != "pronta" for p in _story_state(user.id, report, db)["partes"]):
            provider = get_maps_ai_provider()
            if not provider:
                raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Serviço de IA não disponível")
            changed, error = ai.refresh(report, saved, provider.generate_text, jev_service.check_many, reserve_model_for(provider))
            for part_id, row in changed.items():
                dados = json.dumps({k: row[k] for k in ("descartados", "verificado_por_jev", "fontes", "fontes_chaves")}
                                   | {"gerado_por": provider.get_provider_name()}, ensure_ascii=False)
                entity = rows.get(part_id) or NumerologyPart(user_id=user.id, part=part_id)
                entity.input_hash, entity.texto, entity.dados = row["input_hash"], row["texto"], dados
                db.add(entity)
            db.commit()
            if error:
                print(f"[WARN] História numerológica incompleta: {error}")
        return _story_state(user.id, report, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Erro ao escrever a história do mapa: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao gerar a história do mapa"
        )


def _debt_item(number: int, unified_map: Dict[str, Any], name: str, birth_date: str, row) -> Dict[str, Any]:
    """Uma dívida cármica: o que a obra diz (sempre), onde aparece no mapa e a interpretação salva, se houver."""
    import json
    from app.services import numerology_karma as karma

    debt = karma.load_karma()["dividas"][str(number)]
    item = {"numero": number, "fracao": debt["fracao"], "tema": debt["tema"],
            "origens": karma.origins(unified_map, number), "blocos": karma.debt_blocks(number), "estado": "ausente"}
    if row:
        dados = json.loads(row.dados)
        item.update(
            estado="pronta" if row.input_hash == karma.input_hash(unified_map, name, birth_date, number) else "desatualizada",
            texto=row.texto, descartados=dados["descartados"], verificado_por_jev=dados["verificado_por_jev"],
            fontes=dados["fontes"], gerado_por=dados.get("gerado_por"),
        )
    return item


def _karma_context(authorization: Optional[str], db: Session):
    from app.services import numerology_karma as karma
    from app.services.numerology_report import calculate_unified_map

    user, name, birth_date = _user_and_chart(authorization, db)
    return user, name, birth_date.date().isoformat(), calculate_unified_map(name, birth_date), karma


@router.get("/numerology/karmic-debts")
async def get_karmic_debts(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """Dívidas cármicas do mapa: o que a obra diz de cada uma e a interpretação por IA já salva (sem gerar nada)."""
    from app.models.database import NumerologyPart

    user, name, birth, unified_map, karma = _karma_context(authorization, db)
    rows = {r.part: r for r in db.query(NumerologyPart).filter(NumerologyPart.user_id == user.id)}
    return {
        "conceito": karma.concept_block(),
        "dividas": [_debt_item(n, unified_map, name, birth, rows.get(f"karma{n}")) for n in karma.debts_of(unified_map)],
    }


@router.post("/numerology/karmic-debts/{number}/interpretation", dependencies=[Depends(llm_access("completo"))])
async def interpret_karmic_debt(number: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """Escreve, por demanda, a interpretação de UMA dívida cármica da pessoa e guarda no banco (não repete se já está pronta)."""
    import json
    from app.models.database import NumerologyPart
    from app.services import jev_service
    from app.services.ai_provider_service import get_maps_ai_provider, reserve_model_for

    user, name, birth, unified_map, karma = _karma_context(authorization, db)
    if number not in karma.debts_of(unified_map):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Esta dívida cármica não está no seu mapa")
    part_id = f"karma{number}"
    try:
        row = db.query(NumerologyPart).filter_by(user_id=user.id, part=part_id).first()
        if not row or row.input_hash != karma.input_hash(unified_map, name, birth, number):
            provider = get_maps_ai_provider()
            if not provider:
                raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Serviço de IA não disponível")
            try:
                result = karma.interpret(unified_map, name, birth, number, provider.generate_text, jev_service.check_many,
                                         reserve_model_for(provider))
            except ValueError as e:
                print(f"[WARN] Dívida cármica {number} rejeitada: {e}")
                raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY,
                                    detail="A IA não conseguiu montar uma interpretação confiável agora. Tente novamente.")
            dados = json.dumps({**{k: result[k] for k in ("descartados", "verificado_por_jev", "fontes", "fontes_chaves")},
                                "gerado_por": provider.get_provider_name()}, ensure_ascii=False)
            row = row or NumerologyPart(user_id=user.id, part=part_id)
            row.input_hash, row.texto, row.dados = result["input_hash"], result["texto"], dados
            db.add(row)
            db.commit()
        return _debt_item(number, unified_map, name, birth, row)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Erro ao interpretar a dívida cármica {number}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Erro ao gerar a interpretação da dívida cármica")


@router.get("/numerology/map", response_model=NumerologyMapResponse)
async def get_numerology_map(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Calcula o mapa numerológico completo do usuário autenticado.
    """
    try:
        from app.services.numerology_calculator import NumerologyCalculator
        from app.api.auth import get_current_user
        
        user = get_current_user(authorization, db)
        if user:
            ensure_access(user)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Não autenticado"
            )
        
        birth_chart = db.query(BirthChart).filter(
            BirthChart.user_id == user.id,
            BirthChart.is_primary == True
        ).first()
        
        if not birth_chart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mapa astral não encontrado. Complete o onboarding primeiro."
            )
        
        # Converter birth_date para datetime se necessário
        from datetime import date
        if isinstance(birth_chart.birth_date, datetime):
            birth_date = birth_chart.birth_date
        elif isinstance(birth_chart.birth_date, date):
            birth_date = datetime.combine(birth_chart.birth_date, datetime.min.time())
        elif isinstance(birth_chart.birth_date, str):
            try:
                birth_date = datetime.fromisoformat(birth_chart.birth_date.replace('Z', '+00:00'))
            except:
                birth_date = datetime.strptime(birth_chart.birth_date.split('T')[0], '%Y-%m-%d')
        else:
            raise ValueError(f"Tipo de data não suportado: {type(birth_chart.birth_date)}")
        
        from app.services.numerology_report import calculate_unified_map
        numerology_map = calculate_unified_map(birth_chart.name, birth_date)
        
        return NumerologyMapResponse(**numerology_map)
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao calcular mapa numerológico: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao calcular mapa numerológico: {str(e)}"
        )



@router.post("/numerology/interpretation", dependencies=[Depends(llm_access())], response_model=NumerologyInterpretationResponse)
async def get_numerology_interpretation(
    request: NumerologyInterpretationRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Gera interpretação numerológica completa usando RAG e IA.
    """
    try:
        from app.services.numerology_calculator import NumerologyCalculator
        from app.services.numerology_interpretation.context import describe_master_numbers, retrieve_context
        from app.services.numerology_interpretation.prompts import SYSTEM_PROMPT, build_user_prompt
        from app.services.numerology_interpretation.queries import build_rag_queries
        from app.services.rag_service_fastembed import get_rag_service
        from app.services.ai_provider_service import get_maps_ai_provider
        from app.api.auth import get_current_user
        
        user = get_current_user(authorization, db)
        if user:
            ensure_access(user)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Não autenticado"
            )
        
        birth_chart = db.query(BirthChart).filter(
            BirthChart.user_id == user.id,
            BirthChart.is_primary == True
        ).first()
        
        if not birth_chart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mapa astral não encontrado. Complete o onboarding primeiro."
            )
        
        # Calcular mapa numerológico
        from app.services.numerology_report import calculate_unified_map
        numerology_map = calculate_unified_map(birth_chart.name, birth_chart.birth_date)
        
        # Obter serviços
        rag_service = get_rag_service()
        provider = get_maps_ai_provider()
        
        if not provider:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Serviço de IA não disponível"
            )
        
        # Construir queries expandidas para RAG - buscar informações detalhadas sobre cada número
        queries = build_rag_queries(numerology_map)
        context_text, unique_docs = retrieve_context(rag_service, queries)
        master_note = describe_master_numbers(numerology_map)

        system_prompt = SYSTEM_PROMPT
        user_prompt = build_user_prompt(numerology_map, master_note, context_text)
        
        interpretation_text = provider.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=6000  # Aumentado para permitir interpretação mais detalhada e completa
        )
        
        sources_list = [
            SourceItem(
                source=doc.get('source', 'unknown'),
                page=doc.get('page', 1),
                relevance=doc.get('score', 0.5)
            )
            for doc in unique_docs[:5]
        ]
        
        return NumerologyInterpretationResponse(
            interpretation=interpretation_text,
            sources=sources_list,
            query_used=f"Numerologia - Caminho de Vida {numerology_map['life_path']['number']}",
            generated_by=provider.get_provider_name()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao gerar interpretação numerológica: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar interpretação: {str(e)}"
        )



@router.post("/numerology/birth-grid-quantities", dependencies=[Depends(llm_access())], response_model=BirthGridQuantitiesResponse)
async def get_birth_grid_quantities_interpretation(
    request: BirthGridQuantitiesRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Obtém interpretação sobre o significado das quantidades na grade de nascimento.
    """
    try:
        from app.services.rag_service_fastembed import get_rag_service
        from app.services.ai_provider_service import get_maps_ai_provider
        import re
        
        rag_service = get_rag_service()
        lang = request.language or 'pt'
        provider = get_maps_ai_provider()
        
        if not provider:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Serviço de IA não disponível"
            )
        
        # Buscar contexto do RAG
        queries = [
            "grade numerológica nome data nascimento",
            "quantidade números grade nascimento significado",
            "número aparece muitas vezes grade numerologia"
        ]
        
        all_results = []
        if rag_service:
            for query in queries:
                try:
                    results = rag_service.search(query, top_k=5, expand_query=True, category='numerology')
                    all_results.extend(results)
                except Exception as e:
                    print(f"[WARNING] Erro ao buscar query '{query}': {e}")
        
        # Remover duplicatas
        seen_texts = set()
        unique_results = []
        for result in sorted(all_results, key=lambda x: x.get('score', 0), reverse=True):
            text = result.get('text', '').strip()
            if text and text not in seen_texts and len(text) > 20:
                seen_texts.add(text)
                unique_results.append(result)
                if len(unique_results) >= 15:
                    break
        
        context_text = "\n\n".join([doc.get('text', '') for doc in unique_results[:10] if doc.get('text')])
        
        # Preparar dados da grade
        grid_summary = "\n".join([f"Número {num}: aparece {count} vez(es)" 
                                 for num, count in sorted(request.grid.items()) if count > 0])
        
        # Gerar interpretação com IA
        system_prompt = "Você é um Numerólogo Pitagórico profissional. Explique o significado das quantidades na grade numerológica."
        user_prompt = f"""Grade Numerológica:
{grid_summary}

CONHECIMENTO NUMEROLÓGICO DE REFERÊNCIA:
{context_text[:2000] if context_text else "Informações sobre grade numerológica."}

Explique o significado das quantidades de cada número na grade."""
        
        explanation = provider.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=2000
        )
        
        sources_list = [
            SourceItem(
                source=r.get('source', 'knowledge_base'),
                page=r.get('page', 1),
                relevance=r.get('score', 0.5)
            )
            for r in unique_results[:5]
        ]
        
        return BirthGridQuantitiesResponse(
            explanation=explanation,
            sources=sources_list,
            query_used="Grade Numerológica - Quantidades"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao gerar interpretação de grade: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar interpretação: {str(e)}"
        )
