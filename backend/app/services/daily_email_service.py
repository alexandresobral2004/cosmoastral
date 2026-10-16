"""
Resumo diário por e-mail (opcional). Só vai para quem ligou a opção; cada e-mail traz o
descadastro em um clique. O agendador chama `run_daily_emails` uma vez por dia de manhã.
"""
import hashlib
import hmac
import html
from datetime import date
from typing import Any, Callable, Dict, Optional, Tuple

from app.core.config import settings

SUBJECT = "Sua orientação de hoje · CosmoAstral"


def unsubscribe_token(user_id: int) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"unsub:{user_id}".encode(), hashlib.sha256).hexdigest()


def valid_unsubscribe_token(user_id: int, token: str) -> bool:
    return hmac.compare_digest(unsubscribe_token(user_id), token or "")


def unsubscribe_url(user_id: int) -> str:
    base = settings.PUBLIC_API_URL.rstrip("/")
    return f"{base}/api/daily-guidance/email/unsubscribe?u={user_id}&t={unsubscribe_token(user_id)}"


def build_email(name: Optional[str], guidance: Dict[str, Any], unsub_url: str) -> Tuple[str, str]:
    """(assunto, html). Todo texto vindo de fora passa por escape."""
    esc = html.escape
    texto = guidance["texto"]
    p = guidance["personal"]
    acoes = "".join(
        f'<li style="margin:6px 0">{"✓" if a["tipo"] == "fazer" else "!"} {esc(a["texto"])}</li>'
        for a in texto["acoes"]
    )
    voc = guidance["sky"]["void_of_course"]
    aviso = (f'<p style="background:#fff4d6;padding:10px 12px;border-radius:10px">⏳ Lua fora de curso'
             f'{" até " + esc(voc["ends_at"]) if voc.get("ends_at") else ""}.</p>') if voc.get("active") else ""
    body = f"""<!DOCTYPE html><html lang="pt-BR"><body style="font-family:Arial,sans-serif;color:#160F24;line-height:1.5">
<div style="max-width:560px;margin:0 auto;padding:20px">
<p style="color:#6B6578;font-size:13px">{esc(guidance["date"])}</p>
<h1 style="font-size:20px">Bom dia{", " + esc(name) if name else ""}!</h1>
<p>{esc(texto["clima"])}</p>
{aviso}
<ul style="padding-left:18px">{acoes}</ul>
<p style="color:#6B6578;font-size:13px">Seus números de hoje: dia pessoal {p["day"]}, mês {p["month"]}, ano {p["year"]}.</p>
<p><a href="https://www.cosmoastral.com.br/dashboard" style="color:#7C4DDB">Ver a leitura completa</a></p>
<hr style="border:0;border-top:1px solid #ECE8F0;margin:24px 0">
<p style="color:#6B6578;font-size:12px">Orientação para reflexão e planejamento, baseada em tendências.
Você recebe este resumo porque ativou a opção no CosmoAstral.
<a href="{esc(unsub_url)}" style="color:#6B6578">Parar de receber</a>.</p>
</div></body></html>"""
    return SUBJECT, body


def run_daily_emails(db, today: date, get_guidance: Callable, send: Callable,
                     limit: int = 500) -> Dict[str, int]:
    """Envia o resumo a quem ligou a opção e ainda não recebeu hoje. Falha de envio não marca como enviado."""
    from app.models.database import BirthChart, DailyEmailPref, User

    iso = today.isoformat()
    prefs = (db.query(DailyEmailPref)
             .filter(DailyEmailPref.enabled == True)  # noqa: E712
             .filter((DailyEmailPref.last_sent == None) | (DailyEmailPref.last_sent != iso))  # noqa: E711
             .limit(limit).all())
    result = {"sent": 0, "failed": 0, "skipped": 0}
    for pref in prefs:
        user = db.query(User).filter_by(id=pref.user_id).first()
        chart = db.query(BirthChart).filter_by(user_id=pref.user_id, is_primary=True).first()
        if not user or not user.is_active or not chart:
            result["skipped"] += 1
            continue
        try:
            guidance = get_guidance(db, user.id, chart, today)
            subject, body = build_email(user.name, guidance, unsubscribe_url(user.id))
            ok = send(user.email, subject, body, {
                "List-Unsubscribe": f"<{unsubscribe_url(user.id)}>",
                "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
            })
        except Exception as e:  # um usuário com erro não derruba os demais
            print(f"[DAILY-EMAIL] Erro para o usuário {user.id}: {type(e).__name__}: {e}")
            ok = False
        if ok:
            pref.last_sent = iso
            db.commit()
            result["sent"] += 1
        else:
            result["failed"] += 1
    return result
