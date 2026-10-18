"""Interpretações geradas uma vez e guardadas no banco, por usuário.

O mapa natal não muda, então a IA só roda na primeira vez (ou quando os dados usados mudam).
GET consulta o que está salvo (sem IA, sem rate limit); POST gera e salva.
Política de acesso (autenticação e rate limit do POST) em app/api/interpretation/__init__.py.
"""
import hashlib
import json
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencies import llm_access, require_user
from app.api.interpretation.rag_queries import InterpretationRequest, get_interpretation
from app.core.database import get_db
from app.services import ai_access
from app.models.database import User, UserInterpretation

router = APIRouter()

KINDS = {"lunar_nodes"}
# Respostas que não são interpretação: nunca ficam salvas, para tentar de novo depois.
_NOT_SAVED = {"error", "none"}


class SavedInterpretationRequest(BaseModel):
    kind: str
    language: str = "pt"
    # Dados do mapa que alimentam o texto (e só eles entram no hash; inclui a versão do prompt).
    input: Dict[str, Any]


class GenerateSavedRequest(SavedInterpretationRequest):
    custom_query: str


def _check(kind: str, language: str) -> None:
    if kind not in KINDS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tipo de interpretação inválido")
    if language not in ("pt", "en"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Idioma inválido")


def _hash(input_data: Dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(input_data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _saved(db: Session, user_id: int, kind: str, language: str) -> Optional[UserInterpretation]:
    return db.query(UserInterpretation).filter_by(user_id=user_id, kind=kind, language=language).first()


def _result(row: UserInterpretation) -> Dict[str, Any]:
    return {"found": True, "interpretation": row.texto, "generated_by": row.generated_by}


@router.post("/interpretation/saved/lookup")
def lookup_saved_interpretation(
    request: SavedInterpretationRequest, user: User = Depends(require_user), db: Session = Depends(get_db)
):
    """Devolve a interpretação salva se ela foi feita com estes mesmos dados; senão `found: false`."""
    _check(request.kind, request.language)
    row = _saved(db, user.id, request.kind, request.language)
    if row and row.input_hash == _hash(request.input):
        return _result(row)
    return {"found": False}


@router.post("/interpretation/saved/generate", dependencies=[Depends(llm_access(check_quota=False))])
def generate_saved_interpretation(
    request: GenerateSavedRequest, user: User = Depends(require_user), db: Session = Depends(get_db)
):
    """Gera com a IA e salva (substitui a anterior se os dados mudaram). Se já está salva, não gera de novo."""
    _check(request.kind, request.language)
    input_hash = _hash(request.input)
    row = _saved(db, user.id, request.kind, request.language)
    if row and row.input_hash == input_hash:
        return _result(row)

    ai_access.ensure_generation()
    result = get_interpretation(InterpretationRequest(custom_query=request.custom_query, use_groq=True))
    if result.generated_by in _NOT_SAVED or not result.interpretation:
        # Falha ou "sem informações": mostra a mensagem, mas não grava.
        return {"found": False, "saved": False, "interpretation": result.interpretation, "generated_by": result.generated_by}

    if row:
        row.input_hash, row.texto, row.generated_by = input_hash, result.interpretation, result.generated_by
    else:
        row = UserInterpretation(
            user_id=user.id, kind=request.kind, language=request.language,
            input_hash=input_hash, texto=result.interpretation, generated_by=result.generated_by,
        )
        db.add(row)
    db.commit()
    return {**_result(row), "saved": True}
