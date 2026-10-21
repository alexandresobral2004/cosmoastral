"""
Serviço de email para envio de códigos de verificação usando Resend.
"""
import secrets
from datetime import datetime

import httpx

from app.core.config import settings

RESEND_API_URL = "https://api.resend.com/emails"
RESEND_TIMEOUT_SECONDS = 15


CODE_TTL_MINUTES = 5  # validade do código de confirmação do cadastro


def generate_verification_code() -> str:
    """Gera um código de verificação de 6 dígitos."""
    return str(secrets.randbelow(900000) + 100000)


def _build_html(name: str, code: str) -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .code {{ font-size: 32px; font-weight: bold; color: #4F46E5; text-align: center;
                     padding: 20px; background-color: #F3F4F6; border-radius: 8px;
                     letter-spacing: 5px; margin: 20px 0; }}
            .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #E5E7EB;
                      color: #6B7280; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Verifique seu email - CosmoAstral</h1>
            <p>Olá {name},</p>
            <p>Seu código de verificação é:</p>
            <div class="code">{code}</div>
            <p>Este código expira em <strong>{CODE_TTL_MINUTES} minutos</strong>.</p>
            <p>Se você não solicitou este código, ignore este email.</p>
            <div class="footer">
                <p>Atenciosamente,<br>Equipe CosmoAstral</p>
            </div>
        </div>
    </body>
    </html>
    """


def send_verification_email(email: str, code: str, name: str) -> bool:
    """
    Envia email de verificação com código de 6 dígitos usando Resend.
    Esta função é executada em background e não bloqueia a resposta da API.

    Args:
        email: Email do destinatário
        code: Código de verificação
        name: Nome do usuário

    Returns:
        bool: True se enviado com sucesso, False caso contrário
    """
    if not settings.RESEND_API_KEY:
        # Sem chave (desenvolvimento): o código vai para o log para permitir o cadastro.
        print(f"[EMAIL] RESEND_API_KEY não configurada - código de verificação para {email}: {code}")
        return True

    payload = {
        "from": f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>",
        "to": [email],
        "subject": "Verifique seu email - CosmoAstral",
        "html": _build_html(name, code),
    }
    headers = {"Authorization": f"Bearer {settings.RESEND_API_KEY}"}

    try:
        response = httpx.post(RESEND_API_URL, json=payload, headers=headers,
                              timeout=RESEND_TIMEOUT_SECONDS)
    except httpx.HTTPError as e:
        print(f"[EMAIL] Falha de rede ao enviar para {email}: {type(e).__name__}: {e}")
        return False

    if response.is_success:
        print(f"[EMAIL] Enviado para {email} (id {response.json().get('id')}) "
              f"em {datetime.now().isoformat()}")
        return True

    print(f"[EMAIL] Resend recusou o envio para {email}: "
          f"HTTP {response.status_code} - {response.text[:300]}")
    return False


def send_email(to: str, subject: str, html: str, headers: dict = None) -> bool:
    """Envia um e-mail qualquer pelo Resend. Sem RESEND_API_KEY (desenvolvimento) só registra no log."""
    if not settings.RESEND_API_KEY:
        print(f"[EMAIL] RESEND_API_KEY não configurada - e-mail '{subject}' para {to} não enviado")
        return False
    payload = {"from": f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>", "to": [to],
               "subject": subject, "html": html}
    if headers:
        payload["headers"] = headers
    try:
        response = httpx.post(RESEND_API_URL, json=payload,
                              headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
                              timeout=RESEND_TIMEOUT_SECONDS)
    except httpx.HTTPError as e:
        print(f"[EMAIL] Falha de rede ao enviar para {to}: {type(e).__name__}: {e}")
        return False
    if response.is_success:
        print(f"[EMAIL] Enviado '{subject}' para {to} (id {response.json().get('id')})")
        return True
    print(f"[EMAIL] Resend recusou o envio para {to}: HTTP {response.status_code} - {response.text[:300]}")
    return False


def is_verification_code_valid(user_code: str, stored_code: str, expires_at: datetime) -> bool:
    """
    Verifica se o código de verificação é válido.

    Args:
        user_code: Código digitado pelo usuário
        stored_code: Código armazenado no banco
        expires_at: Data de expiração do código

    Returns:
        bool: True se válido, False caso contrário
    """
    if not all([user_code, stored_code, expires_at]):
        return False

    if expires_at < datetime.now():
        return False

    return user_code == stored_code
