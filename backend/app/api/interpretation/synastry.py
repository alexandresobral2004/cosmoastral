import logging
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.api.dependencies import require_user
from app.core.database import get_db
from app.models.database import User
from app.services import ai_access, saved_interpretations


logger = logging.getLogger(__name__)
router = APIRouter()

SAVED_VERSION = "v1"  # troque para invalidar os textos salvos quando o prompt mudar


class SynastryRequest(BaseModel):
    sign1: str  # Signo da primeira pessoa
    sign2: str  # Signo da segunda pessoa
    language: str = 'pt'  # Idioma da interpretação
    regenerate: bool = False  # true = o usuário pediu para atualizar: gera de novo e substitui o texto salvo



class SynastryResponse(BaseModel):
    interpretation: str
    generated_by: str
    sign1_info: Optional[str] = None  # Informações sobre signo 1
    sign2_info: Optional[str] = None  # Informações sobre signo 2
    saved: bool = False
    updated_at: Optional[str] = None



@router.post("/synastry/interpretation", response_model=SynastryResponse)
async def get_synastry_interpretation(
    request: SynastryRequest,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """
    Sinastria entre dois signos: busca as características de cada signo no RAG
    (app.services.synastry.context) e pede a interpretação à LLM (prompts em .prompts).
    """
    try:
        from app.services.ai_provider_service import get_ai_provider
        from app.services.rag_service_fastembed import get_rag_service
        from app.services.synastry.context import InsufficientContextError, build_synastry_context
        from app.services.synastry.prompts import build_prompts

        lang = request.language.lower()
        sign1 = request.sign1.strip()
        sign2 = request.sign2.strip()

        # Cada par de signos fica guardado no banco até o usuário atualizar
        saved_kind = f"synastry_{sign1}_{sign2}"[:40]
        saved_hash = saved_interpretations.input_hash([SAVED_VERSION, sign1, sign2, lang])
        if not request.regenerate:
            row = saved_interpretations.current(db, user.id, saved_kind, lang, saved_hash)
            if row:
                return SynastryResponse(interpretation=row.texto, generated_by=row.generated_by or "", saved=True,
                                        updated_at=saved_interpretations.saved_at(row))

        rag_service = get_rag_service()
        provider = get_ai_provider(use_cache=not request.regenerate)
        if not provider:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Serviço de IA não disponível"
            )

        try:
            context = build_synastry_context(rag_service, sign1, sign2, lang)
        except InsufficientContextError as exc:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

        system_prompt, user_prompt = build_prompts(lang, sign1, sign2, context.full_context)
        ai_access.ensure_generation()
        interpretation = provider.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=4000
        )

        saved = None
        if interpretation and interpretation.strip():
            saved = saved_interpretations.save(db, user.id, saved_kind, lang, saved_hash,
                                               interpretation.strip(), provider.get_provider_name())

        return SynastryResponse(
            interpretation=interpretation.strip(),
            generated_by=provider.get_provider_name(),
            sign1_info=context.sign1_raw[:500] if context.sign1_raw else None,
            sign2_info=context.sign2_raw[:500] if context.sign2_raw else None,
            saved=saved is not None,
            updated_at=saved_interpretations.saved_at(saved) if saved else None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Erro ao gerar interpretação de sinastria")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar interpretação de sinastria: {str(e)}"
        )
