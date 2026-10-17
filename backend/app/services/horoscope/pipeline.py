"""Rotina do horóscopo: gera o que falta de diário, semanal e mensal para os 12 signos.

Idempotente: uma edição (período, signo, chave) nunca é escrita duas vezes, então rodar todo dia, ou depois de
um reinício, só completa o que está faltando (inclusive a semana ou o mês perdidos).

Tudo passa pelo Jev: só vai ao ar (PUBLICADO) o texto que o Jev aprovou de forma explícita. Sem chave do Jev, com o
Jev fora do ar ou com o texto reprovado, a edição fica como RASCUNHO para o administrador ler e aprovar.
"""
from datetime import date
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.database import Horoscope
from app.services.horoscope import sky, writer
from app.services.horoscope.constants import PERIODS, SIGNS


def ensure_period(db: Session, period: str, ref: date, generate: Optional[Callable[..., str]] = None,
                  verify: Optional[Callable] = None) -> Dict[str, Any]:
    """Cria as edições que faltam do período que contém `ref`. Sem IA (ou se ela falhar), usa o texto-modelo."""
    w = sky.window(period, ref)
    have = {h.sign for h in db.query(Horoscope).filter_by(period=period, period_key=w["key"]).all()}
    missing = [s for s in SIGNS if s["slug"] not in have]
    if not missing:
        return {"period": period, "key": w["key"], "created": 0, "skipped": "já existe"}
    shared = sky.sky(period, ref)
    created: List[str] = []
    fallbacks = drafts = 0
    for s in missing:
        facts = sky.for_sign(shared, s["name"])
        text = writer.ai_text(facts, period, generate, verify) if generate else None
        if text is None:  # o texto-modelo também passa pelo Jev
            text, fallbacks = writer.fallback_text(facts, period), fallbacks + 1
            if verify:
                text["verificado_por_jev"] = verify(writer.joined(text), writer.user_prompt(facts)) is True
        approved = bool(text["verificado_por_jev"])
        drafts += 0 if approved else 1
        db.add(Horoscope(period=period, sign=s["slug"], period_key=w["key"], period_label=w["label"],
                         status="PUBLICADO" if approved else "RASCUNHO",
                         summary=text["resumo"], tip=text["dica"], areas=text["areas"], facts=facts,
                         generated_by=text["gerado_por"], jev_checked=approved))
        db.commit()  # uma edição por vez: se cair no meio, o que já saiu fica e a próxima rodada completa
        created.append(s["slug"])
    return {"period": period, "key": w["key"], "created": len(created), "fallbacks": fallbacks,
            "rascunhos": drafts}


def run_all(db: Session, today: date, generate: Optional[Callable[..., str]] = None,
            verify: Optional[Callable] = None) -> List[Dict[str, Any]]:
    out = []
    for period in PERIODS:
        try:
            out.append(ensure_period(db, period, today, generate, verify))
        except Exception as e:
            db.rollback()
            out.append({"period": period, "error": f"{type(e).__name__}: {e}"})
    return out
