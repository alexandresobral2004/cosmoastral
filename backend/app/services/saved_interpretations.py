"""Guarda e consulta interpretações de IA por usuário (tabela `user_interpretations`).

O texto fica salvo até os dados do mapa mudarem ou o usuário pedir para atualizar.
`input_hash` resume os dados usados: se mudou, o texto salvo está desatualizado.
"""
import hashlib
import json
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models.database import UserInterpretation


def input_hash(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def find(db: Session, user_id: int, kind: str, language: str) -> Optional[UserInterpretation]:
    return db.query(UserInterpretation).filter_by(user_id=user_id, kind=kind, language=language).first()


def save(db: Session, user_id: int, kind: str, language: str, hash_: str, texto: str,
         generated_by: Optional[str]) -> UserInterpretation:
    """Grava a interpretação, substituindo a anterior do mesmo usuário, tipo e idioma."""
    row = find(db, user_id, kind, language)
    if row:
        row.input_hash, row.texto, row.generated_by = hash_, texto, generated_by
    else:
        row = UserInterpretation(user_id=user_id, kind=kind, language=language,
                                 input_hash=hash_, texto=texto, generated_by=generated_by)
        db.add(row)
    db.commit()
    db.refresh(row)
    return row


def saved_at(row: UserInterpretation) -> Optional[str]:
    moment = row.updated_at or row.created_at
    return moment.isoformat() if moment else None


def current(db: Session, user_id: int, kind: str, language: str, hash_: str) -> Optional[UserInterpretation]:
    """Texto salvo feito com estes mesmos dados, ou None."""
    row = find(db, user_id, kind, language)
    return row if row and row.input_hash == hash_ else None
