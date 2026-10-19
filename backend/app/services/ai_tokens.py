"""Registro dos tokens gastos em cada chamada à IA e custo estimado.

Cada chamada ao provedor grava uma linha em `ai_calls` (modelo, tokens de entrada, de saída e de raciocínio, tempo).
Quem gerou (usuário) e para quê (rota ou chat) vêm do contexto da requisição, definido por `set_scope`.
Gravar nunca derruba a geração: se o banco falhar, o erro vai para o log e o texto segue.
"""
import json
import logging
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database import AiCall

logger = logging.getLogger(__name__)

# (US$ por 1M tokens de entrada, US$ por 1M de saída). Só preços consultados; modelo fora da tabela fica sem custo.
PRICES_USD_PER_M: Dict[str, Tuple[float, float]] = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}

def prices() -> Dict[str, Tuple[float, float]]:
    """Tabela de preços: a do código mais o que vier em AI_PRICES_USD_PER_M (ex.: {"gpt-5.6-luna": [1.25, 10]})."""
    table = dict(PRICES_USD_PER_M)
    raw = (settings.AI_PRICES_USD_PER_M or "").strip()
    if not raw:
        return table
    try:
        for model, pair in json.loads(raw).items():
            table[str(model)] = (float(pair[0]), float(pair[1]))
    except (ValueError, TypeError, IndexError, AttributeError) as e:
        logger.error("[ai_tokens] AI_PRICES_USD_PER_M inválida (%s); usando só a tabela do código", e)
        return dict(PRICES_USD_PER_M)
    return table


_scope: ContextVar[Tuple[Optional[int], str]] = ContextVar("ai_call_scope", default=(None, "outro"))


def set_scope(user_id: Optional[int], feature: str) -> None:
    """Define de quem é e para que serve as próximas chamadas de IA desta requisição."""
    _scope.set((user_id, feature[:80]))


def _read(usage: Any, name: str) -> int:
    value = usage.get(name) if isinstance(usage, dict) else getattr(usage, name, None)
    return int(value or 0)


def record(model: str, usage: Any, duration_ms: int) -> None:
    """Grava os tokens de uma chamada. `usage` é o objeto `response.usage` da OpenAI (ou um dict equivalente)."""
    if usage is None:
        logger.warning("[ai_tokens] resposta de %s sem 'usage'; tokens não registrados", model)
        return
    details = usage.get("completion_tokens_details") if isinstance(usage, dict) else getattr(usage, "completion_tokens_details", None)
    user_id, feature = _scope.get()
    try:
        from app.core.database import SessionLocal

        with SessionLocal() as db:
            db.add(AiCall(
                user_id=user_id, feature=feature, model=model[:60],
                prompt_tokens=_read(usage, "prompt_tokens"), completion_tokens=_read(usage, "completion_tokens"),
                reasoning_tokens=_read(details, "reasoning_tokens") if details else 0, duration_ms=duration_ms,
            ))
            db.commit()
    except Exception as e:  # nunca quebra a geração por causa do registro
        logger.error("[ai_tokens] falha ao gravar o uso de %s (%s): %s", model, feature, e)


def cost_brl(model: str, prompt_tokens: int, completion_tokens: int) -> Optional[float]:
    """Custo estimado em R$, ou None se o preço do modelo não está na tabela."""
    price = prices().get(model)
    if not price:
        return None
    usd = (prompt_tokens * price[0] + completion_tokens * price[1]) / 1_000_000
    return round(usd * settings.AI_USD_BRL, 4)


def summary(db: Session, days: int = 30) -> Dict[str, Any]:
    """Totais por rota e por modelo nos últimos `days` dias, com custo estimado onde há preço."""
    since = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (db.query(AiCall.feature, AiCall.model, func.count(AiCall.id), func.sum(AiCall.prompt_tokens),
                     func.sum(AiCall.completion_tokens), func.sum(AiCall.reasoning_tokens),
                     func.count(func.distinct(AiCall.user_id)))
            .filter(AiCall.created_at >= since).group_by(AiCall.feature, AiCall.model).all())
    by_feature: Dict[str, Dict[str, Any]] = {}
    by_model: Dict[str, Dict[str, Any]] = {}
    for feature, model, calls, p, c, r, users in rows:
        p, c, r = int(p or 0), int(c or 0), int(r or 0)
        cost = cost_brl(model, p, c)
        for bucket, key in ((by_feature, feature), (by_model, model)):
            row = bucket.setdefault(key, {"chamadas": 0, "tokens_entrada": 0, "tokens_saida": 0, "tokens_raciocinio": 0,
                                          "custo_brl": 0.0, "custo_incompleto": False})
            row["chamadas"] += calls
            row["tokens_entrada"] += p
            row["tokens_saida"] += c
            row["tokens_raciocinio"] += r
            if cost is None:
                row["custo_incompleto"] = True
            else:
                row["custo_brl"] = round(row["custo_brl"] + cost, 4)
    total = {k: sum(v[k] for v in by_model.values()) for k in ("chamadas", "tokens_entrada", "tokens_saida", "tokens_raciocinio")}
    total["custo_brl"] = round(sum(v["custo_brl"] for v in by_model.values()), 4)
    total["custo_incompleto"] = any(v["custo_incompleto"] for v in by_model.values())
    return {"dias": days, "por_rota": by_feature, "por_modelo": by_model, "total": total,
            "cambio_usd_brl": settings.AI_USD_BRL}
