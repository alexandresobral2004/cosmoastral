"""Cliente mínimo do Mercado Pago para assinaturas (API de preapproval) e validação do webhook.

Documentação: https://www.mercadopago.com.br/developers/pt/docs/subscriptions
O token fica em MP_ACCESS_TOKEN (.env); nada daqui é impresso em log.
"""
import hashlib
import hmac
import logging
import time
from decimal import Decimal
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings

TIMEOUT_S = 15
logger = logging.getLogger(__name__)
if not logger.handlers:
    # o app não configura o logging: sem isto os INFO daqui (e do diagnóstico) somem e só WARNING+ chega ao log do Railway
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    logger.addHandler(_handler)
    logger.setLevel(logging.INFO)


class MercadoPagoError(Exception):
    """Falha ao falar com o Mercado Pago (rede, token ou recusa)."""


def enabled() -> bool:
    return bool((settings.MP_ACCESS_TOKEN or "").strip())


def diagnose() -> Dict[str, Any]:
    """Estado da configuração do Mercado Pago, sem expor o token (só tamanho, prefixo do tipo e sinais de erro de digitação)."""
    raw = settings.MP_ACCESS_TOKEN or ""
    token = raw.strip()
    problems = []
    if not token:
        problems.append("MP_ACCESS_TOKEN vazio ou não definido neste serviço (confira o serviço e o redeploy no Railway)")
    if token and token != token.strip("\"'"):
        problems.append("MP_ACCESS_TOKEN com aspas no valor")
    if raw != raw.strip():
        problems.append("MP_ACCESS_TOKEN com espaço ou quebra de linha nas pontas")
    if token and not token.startswith(("APP_USR-", "TEST-")):
        problems.append("MP_ACCESS_TOKEN com formato inesperado (esperado APP_USR-... ou TEST-...)")
    if not (settings.MP_WEBHOOK_SECRET or "").strip():
        problems.append("MP_WEBHOOK_SECRET vazio: o webhook recusa tudo e a assinatura não é confirmada")
    return {
        "enabled": enabled(),
        "token_length": len(token),
        "token_kind": token.split("-", 1)[0] if "-" in token else None,
        "webhook_secret_set": bool((settings.MP_WEBHOOK_SECRET or "").strip()),
        "api_base": settings.MP_API_BASE,
        "problems": problems,
    }


def log_status(where: str) -> None:
    """Registra no log por que a cobrança está ligada ou desligada; nunca imprime o token."""
    info = diagnose()
    if info["enabled"] and not info["problems"]:
        logger.info("[billing] %s: Mercado Pago ativo (token %s, %d caracteres)", where, info["token_kind"], info["token_length"])
    else:
        logger.warning("[billing] %s: Mercado Pago %s; problemas: %s", where,
                       "ativo com ressalvas" if info["enabled"] else "DESLIGADO", "; ".join(info["problems"]) or "nenhum")


def _mask_email(email: str) -> str:
    """`maria@gmail.com` vira `m***@gmail.com`: o log mostra o domínio (útil p/ conta de teste) sem expor a pessoa."""
    local, _, domain = (email or "").partition("@")
    return f"{local[:1]}***@{domain}" if domain else "(sem e-mail)"


def back_url() -> str:
    return (settings.MP_BACK_URL or f"{settings.SITE_URL.rstrip('/')}/assinatura/retorno").strip()


def _request(method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not enabled():
        raise MercadoPagoError("Mercado Pago não está configurado")
    started = time.monotonic()
    try:
        response = httpx.request(
            method, f"{settings.MP_API_BASE.rstrip('/')}{path}", json=body, timeout=TIMEOUT_S,
            headers={"Authorization": f"Bearer {settings.MP_ACCESS_TOKEN.strip()}"},
        )
    except httpx.HTTPError as e:
        logger.error("[billing] %s %s: sem resposta do Mercado Pago após %.1fs (%s)",
                     method, path, time.monotonic() - started, type(e).__name__)
        raise MercadoPagoError(f"Sem resposta do Mercado Pago: {type(e).__name__}") from e
    elapsed = time.monotonic() - started
    if response.status_code >= 400:
        # o corpo da recusa traz o motivo (cartão, token de teste x produção, e-mail do pagador); não leva segredos
        logger.error("[billing] %s %s: Mercado Pago recusou (%d) em %.1fs: %s",
                     method, path, response.status_code, elapsed, response.text[:500])
        raise MercadoPagoError(f"Mercado Pago recusou ({response.status_code}): {response.text[:300]}")
    logger.info("[billing] %s %s: Mercado Pago respondeu %d em %.1fs", method, path, response.status_code, elapsed)
    return response.json()


def create_subscription(*, reason: str, amount: Decimal, payer_email: str, external_reference: str,
                        card_token_id: Optional[str] = None) -> Dict[str, Any]:
    """Cria a assinatura mensal. Sem cartão fica `pending` e a resposta traz `init_point` (link do checkout).

    Com `card_token_id` (cartão tokenizado no navegador) nasce `authorized`, sem sair do site.
    """
    body: Dict[str, Any] = {
        "reason": reason,
        "external_reference": external_reference,
        "payer_email": payer_email,
        "back_url": back_url(),
        "status": "authorized" if card_token_id else "pending",
        "auto_recurring": {
            "frequency": 1,
            "frequency_type": "months",
            "transaction_amount": float(amount),
            "currency_id": "BRL",
        },
    }
    if card_token_id:
        body["card_token_id"] = card_token_id
    logger.info("[billing] Criando assinatura %s: R$ %s por mês, status pedido %r, cartão %s, pagador %s, back_url %s",
                external_reference, amount, body["status"], "tokenizado" if card_token_id else "não enviado",
                _mask_email(payer_email), body["back_url"])
    return _request("POST", "/preapproval", body)


def get_subscription(preapproval_id: str) -> Dict[str, Any]:
    return _request("GET", f"/preapproval/{preapproval_id}")


def cancel_subscription(preapproval_id: str) -> Dict[str, Any]:
    return _request("PUT", f"/preapproval/{preapproval_id}", {"status": "cancelled"})


def verify_signature(*, x_signature: Optional[str], x_request_id: Optional[str], data_id: Optional[str],
                     secret: Optional[str]) -> bool:
    """Confere o cabeçalho x-signature (`ts=...,v1=...`) do webhook.

    A mensagem é `id:<data.id>;request-id:<x-request-id>;ts:<ts>;` (partes ausentes saem do modelo) e o `v1` é o
    HMAC-SHA256 em hexadecimal dessa mensagem com a assinatura secreta do painel. Não checa a idade do `ts`: o
    webhook sempre consulta o estado atual no Mercado Pago, então repetir uma notificação não muda nada.
    """
    if not (x_signature and secret and secret.strip()):
        logger.warning("[billing] Webhook sem verificação possível: x-signature %s, segredo %s",
                       "presente" if x_signature else "AUSENTE", "definido" if (secret or "").strip() else "VAZIO")
        return False
    partes = dict(p.strip().split("=", 1) for p in x_signature.split(",") if "=" in p)
    ts, v1 = partes.get("ts"), partes.get("v1")
    if not (ts and v1):
        logger.warning("[billing] Webhook com x-signature malformado (ts %s, v1 %s)", "ok" if ts else "falta", "ok" if v1 else "falta")
        return False
    manifesto = ""
    if data_id:
        manifesto += f"id:{data_id.lower()};"
    if x_request_id:
        manifesto += f"request-id:{x_request_id};"
    manifesto += f"ts:{ts};"
    esperado = hmac.new(secret.strip().encode(), manifesto.encode(), hashlib.sha256).hexdigest()
    confere = hmac.compare_digest(esperado, v1.strip())
    if not confere:
        logger.warning("[billing] Webhook: HMAC não bate (manifesto montado com %s)",
                       ", ".join(k for k, ok in (("id", data_id), ("request-id", x_request_id), ("ts", ts)) if ok))
    return confere
