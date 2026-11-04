"""Catálogo dos planos de assinatura e o plano efetivo de cada usuário.

Os preços são os da proposta em docs/ESTUDO_CUSTOS_E_ASSINATURAS.md; o valor cobrado no Mercado Pago sai sempre
daqui, nunca do que o navegador enviar.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Plan:
    id: str
    nome: str
    preco: Decimal  # R$ por mês
    geracoes_ia_mes: int
    mensagens_chat_mes: int
    recursos: List[str]


PLANS: Dict[str, Plan] = {p.id: p for p in (
    Plan("free", "Gratuito", Decimal("0"), 3, 0,
         ["Blog, guia de astrologia e horóscopo", "Cálculo do mapa e da numerologia", "3 interpretações por IA por mês"]),
    Plan("essencial", "Essencial", Decimal("14.90"), 30, 0,
         ["Interpretação do mapa natal, planetas e nodos", "Numerologia completa", "Texto do dia por e-mail"]),
    Plan("completo", "Completo", Decimal("29.90"), 100, 0,
         ["Tudo do Essencial", "Revolução solar e sinastria", "Dívidas cármicas"]),
    Plan("mestre", "Mestre", Decimal("59.90"), 100, 300,
         ["Tudo do Completo", "Chat com o seu mapa astral e numerológico (300 mensagens/mês)"]),
)}

_ORDEM = ["free", "essencial", "completo", "mestre"]


REGRET_DAYS = 7          # direito de desistir da compra online
EARLY_QUOTA_FACTOR = 0.3  # nesses dias a cota de IA vale só 30%: quem desiste não consome o mês inteiro


def in_regret_window(authorized_at: Optional[datetime], now: Optional[datetime] = None) -> bool:
    if not authorized_at:
        return False
    return (now or datetime.now(timezone.utc)) - as_utc(authorized_at) <= timedelta(days=REGRET_DAYS)


def quota_for(plan: Plan, authorized_at: Optional[datetime] = None) -> Dict[str, int]:
    """Cotas mensais de IA e de chat; reduzidas nos primeiros 7 dias da assinatura paga."""
    factor = EARLY_QUOTA_FACTOR if is_paid(plan.id) and in_regret_window(authorized_at) else 1
    return {"geracoes_ia_mes": int(plan.geracoes_ia_mes * factor), "mensagens_chat_mes": int(plan.mensagens_chat_mes * factor)}


def is_paid(plan_id: str) -> bool:
    return plan_id in PLANS and plan_id != "free"


def at_least(plan_id: str, minimum: str) -> bool:
    """O plano `plan_id` é igual ou superior a `minimum`?"""
    return _ORDEM.index(best_plan([plan_id])) >= _ORDEM.index(best_plan([minimum]))


def best_plan(plan_ids: List[str]) -> str:
    """O plano mais alto da lista (free se vazia ou desconhecida)."""
    validos = [p for p in plan_ids if p in PLANS]
    return max(validos, key=_ORDEM.index) if validos else "free"


def as_utc(moment: datetime) -> datetime:
    """Datas vindas do SQLite chegam sem fuso; tratamos como UTC."""
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def plan_of(user) -> Plan:
    """Plano efetivo: o maior entre o da assinatura (até `plan_until`, se houver) e o liberado pelo administrador
    (`plan_granted` vale mesmo sem nenhuma assinatura paga); quem foi marcado premium vale, no mínimo, Completo;
    administradores (marcados ou fixos em ADMIN_EMAILS) valem Mestre."""
    if is_admin(user):
        return PLANS["mestre"]
    plan_id = best_plan([getattr(user, "plan", None) or "free"])
    until = getattr(user, "plan_until", None)
    if until and as_utc(until) <= datetime.now(timezone.utc):
        plan_id = "free"
    plan_id = best_plan([plan_id, getattr(user, "plan_granted", None) or "free"])
    if getattr(user, "is_premium", False):
        plan_id = best_plan([plan_id, "completo"])
    return PLANS[plan_id]


def is_admin(user) -> bool:
    """Administrador: marcado no cadastro ou listado em ADMIN_EMAILS."""
    return bool(getattr(user, "is_admin", False)) or _is_fixed_admin(user)


def _is_fixed_admin(user) -> bool:
    from app.core.config import settings  # importado aqui: plans não depende da configuração para o catálogo
    fixed = {e.strip().lower() for e in (settings.ADMIN_EMAILS or "").split(",") if e.strip()}
    return (getattr(user, "email", "") or "").lower() in fixed
