"""Mini mapas gratuitos do blog (isca para captar leads), com confirmação por e-mail em duas etapas.

O pedido só guarda os dados e envia um link de confirmação; o mapa sai (e o lead passa a contar) depois do
clique. Assim ninguém recebe mapa por e-mail digitado por outra pessoa, e a lista não enche de endereços falsos."""
import csv
import hashlib
import hmac
import io
import logging
import re
import secrets
import threading
import time
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.core.config import settings
from app.core.database import SessionLocal, get_db
from app.core.rate_limit import RateLimitExceeded, SlidingWindowLimiter
from app.models.database import ReadingLead
from app.services import email_service, jev_service, mini_reading
from app.services.swiss_ephemeris_calculator import calculate_birth_chart

logger = logging.getLogger(__name__)
router = APIRouter()

# Em memória, por processo (com mais de uma instância o limite efetivo multiplica; trocar por Redis).
_ip_limiter = SlidingWindowLimiter(max_calls=5, window_seconds=3600)
_email_limiter = SlidingWindowLimiter(max_calls=3, window_seconds=86400)

NAME_RE = re.compile(r"^[^\W\d_]+(?:[ '’\-][^\W\d_]+)*$", re.UNICODE)
DISPOSABLE = {"mailinator.com", "10minutemail.com", "guerrillamail.com", "tempmail.com", "yopmail.com",
              "trashmail.com", "sharklasers.com", "throwawaymail.com"}
TYPO_DOMAINS = {"gmial.com": "gmail.com", "gmai.com": "gmail.com", "gamil.com": "gmail.com",
                "gmail.con": "gmail.com", "hotmial.com": "hotmail.com", "hotmail.con": "hotmail.com",
                "outlok.com": "outlook.com", "yaho.com": "yahoo.com", "yahoo.con": "yahoo.com"}


# Conta anti-robô: o servidor sorteia a conta e entrega só o token; a resposta nunca sai daqui.
CHALLENGE_TTL = 600  # segundos
_used_challenges: dict[str, float] = {}  # nonce -> validade; por processo, impede reaproveitar a mesma conta
_used_lock = threading.Lock()


def _challenge_sig(expires: int, nonce: str, answer: int) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"challenge:{expires}:{nonce}:{answer}".encode(), hashlib.sha256).hexdigest()


def new_challenge() -> dict:
    """Sorteia uma conta simples; o token carrega validade, nonce e uma assinatura que só confere a resposta certa."""
    op = secrets.choice(["+", "-", "×"])
    if op == "×":
        a, b = secrets.randbelow(8) + 2, secrets.randbelow(8) + 2
        answer = a * b
    elif op == "-":
        a, b = secrets.randbelow(15) + 6, secrets.randbelow(5) + 1
        answer = a - b
    else:
        a, b = secrets.randbelow(20) + 1, secrets.randbelow(20) + 1
        answer = a + b
    expires, nonce = int(time.time()) + CHALLENGE_TTL, secrets.token_hex(8)
    return {"a": a, "b": b, "op": op, "token": f"{expires}.{nonce}.{_challenge_sig(expires, nonce, answer)}"}


def check_challenge(token: str, answer: int) -> bool:
    try:
        expires_s, nonce, sig = token.split(".")
        expires = int(expires_s)
    except ValueError:
        return False
    now = time.time()
    if expires < now or not hmac.compare_digest(_challenge_sig(expires, nonce, answer), sig):
        return False
    with _used_lock:
        for key in [k for k, exp in _used_challenges.items() if exp < now]:
            del _used_challenges[key]
        if nonce in _used_challenges:
            return False
        _used_challenges[nonce] = expires
    return True


class _Base(BaseModel):
    challenge_token: str = Field(max_length=200)
    challenge_answer: int = Field(ge=-1000, le=1000)
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    birth_date: date
    marketing_consent: bool = False
    source: Optional[str] = Field(default=None, max_length=60)

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = " ".join(v.split())
        if not NAME_RE.match(v) or len(v) < 2:
            raise ValueError("Informe seu nome com letras, sem números ou símbolos.")
        return v

    @field_validator("birth_date")
    @classmethod
    def _date(cls, v: date) -> date:
        if v > date.today() or v.year < 1900:
            raise ValueError("Data de nascimento inválida.")
        return v

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        v = v.lower()
        domain = v.rsplit("@", 1)[-1]
        if domain in DISPOSABLE:
            raise ValueError("Use um e-mail pessoal, não temporário.")
        if domain in TYPO_DOMAINS:
            raise ValueError(f"Você quis dizer @{TYPO_DOMAINS[domain]}?")
        return v


class AstralIn(_Base):
    birth_time: Optional[str] = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    birth_place: Optional[str] = Field(default=None, max_length=160)


class NumerologyIn(_Base):
    pass


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    return forwarded.split(",")[0].strip() or (request.client.host if request.client else "?")


def _guard(request: Request, payload: _Base) -> None:
    if not check_challenge(payload.challenge_token, payload.challenge_answer):
        raise HTTPException(status_code=422, detail="A conta está errada ou expirou. Resolva a nova conta e tente de novo.")
    try:
        _ip_limiter.check(_client_ip(request))
        _email_limiter.check(payload.email)
    except RateLimitExceeded as exc:
        raise HTTPException(status_code=429, detail="Muitos pedidos. Tente novamente mais tarde.",
                            headers={"Retry-After": str(exc.retry_after)})
    if jev_service.check_name(payload.name) is False:
        raise HTTPException(status_code=422, detail="Informe seu nome verdadeiro para calcular o mapa.")


def confirm_token(lead: ReadingLead) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"reading:{lead.id}:{lead.email}".encode(), hashlib.sha256).hexdigest()


def _confirm_url(lead: ReadingLead) -> str:
    return f"{settings.PUBLIC_API_URL.rstrip('/')}/api/readings/confirm?l={lead.id}&t={confirm_token(lead)}"


def _send_confirmation(lead_id: int) -> None:
    db = SessionLocal()
    try:
        lead = db.get(ReadingLead, lead_id)
        if not lead:
            return
        subject, body = mini_reading.render_confirmation(lead.name, _confirm_url(lead))
        lead.email_sent = bool(email_service.send_email(lead.email, subject, body))
        db.commit()
    finally:
        db.close()


def _save(db: Session, kind: str, p: _Base, **extra) -> ReadingLead:
    lead = ReadingLead(email=p.email, name=p.name, kind=kind, birth_date=p.birth_date.isoformat(),
                       marketing_consent=p.marketing_consent, source=p.source, **extra)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("/readings/challenge")
def get_challenge():
    return new_challenge()


_PENDING = {"status": "confirmar", "message": "Enviamos um e-mail para confirmar o seu endereço. Clique no link para receber o mapa."}


@router.post("/readings/astral", status_code=202)
def request_astral(p: AstralIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    _guard(request, p)
    birth = datetime(p.birth_date.year, p.birth_date.month, p.birth_date.day)
    try:  # valida o cálculo já no pedido, para não confirmar um e-mail e depois falhar
        calculate_birth_chart(birth, p.birth_time or "12:00", p.latitude, p.longitude)
    except Exception:
        logger.exception("Falha ao calcular o mini mapa astral")
        raise HTTPException(status_code=422, detail="Não foi possível calcular o mapa com esses dados.")
    lead = _save(db, "ASTRAL", p, birth_time=p.birth_time, birth_place=p.birth_place,
                 latitude=p.latitude, longitude=p.longitude)
    background.add_task(_send_confirmation, lead.id)
    return _PENDING


@router.post("/readings/numerology", status_code=202)
def request_numerology(p: NumerologyIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    _guard(request, p)
    lead = _save(db, "NUMEROLOGIA", p)
    background.add_task(_send_confirmation, lead.id)
    return _PENDING


def _page(title: str, text: str, status_code: int = 200) -> HTMLResponse:
    body = (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — CosmoAstral</title></head>'
            f'<body style="font-family:Arial,sans-serif;background:#160f24;color:#f6f2ff;display:grid;place-items:center;'
            f'min-height:100vh;margin:0;padding:24px;text-align:center"><div style="max-width:480px">'
            f'<h1 style="color:#ffc27a;font-weight:400">{title}</h1><p style="line-height:1.6">{text}</p>'
            f'<p><a style="color:#ff8904" href="{mini_reading.site()}/blog">Voltar ao blog</a></p></div></body></html>')
    return HTMLResponse(body, status_code=status_code)


@router.get("/readings/confirm")
def confirm_reading(l: int, t: str, background: BackgroundTasks, db: Session = Depends(get_db)):
    """Link do e-mail de confirmação: valida o token, marca o lead como confirmado e envia o mapa uma única vez."""
    lead = db.get(ReadingLead, l)
    if not lead or not hmac.compare_digest(confirm_token(lead), t or ""):
        return _page("Link inválido", "Este link de confirmação não é válido. Peça o mapa novamente no blog.", 400)
    if lead.confirmed_at:
        return _page("E-mail já confirmado", "O seu mapa já foi enviado. Olhe a caixa de entrada e o spam.")
    birth = datetime.fromisoformat(lead.birth_date)
    if lead.kind == "ASTRAL":
        chart = calculate_birth_chart(birth, lead.birth_time or "12:00", lead.latitude, lead.longitude)
        items, notes = mini_reading.build_astral(chart, bool(lead.birth_time)), mini_reading.astral_notes(bool(lead.birth_time))
    else:
        items, notes = mini_reading.build_numerology(lead.name, birth), []
    lead.confirmed_at = datetime.utcnow()
    db.commit()
    subject, body = mini_reading.render_email(lead.kind, lead.name, items, notes)
    background.add_task(email_service.send_email, lead.email, subject, body)
    return _page("E-mail confirmado ✦", "Pronto! Estamos enviando o seu mini mapa agora. Olhe a caixa de entrada e o spam.")


@router.get("/admin/leads")
def list_leads(page: int = 1, page_size: int = 50, consent: Optional[bool] = None,
               db: Session = Depends(get_db), _=Depends(require_admin)):
    page, page_size = max(1, page), min(max(1, page_size), 200)
    q = db.query(ReadingLead).filter(ReadingLead.confirmed_at.isnot(None))  # lead = e-mail confirmado
    if consent is not None:
        q = q.filter(ReadingLead.marketing_consent.is_(consent))
    total = q.count()
    rows = q.order_by(ReadingLead.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "leads": [_lead_row(r) for r in rows]}


@router.get("/admin/leads.csv")
def export_leads(consent: Optional[bool] = True, db: Session = Depends(get_db), _=Depends(require_admin)):
    """CSV para importar na ferramenta de e-mail; por padrão só quem aceitou receber novidades."""
    q = db.query(ReadingLead).filter(ReadingLead.confirmed_at.isnot(None))
    if consent is not None:
        q = q.filter(ReadingLead.marketing_consent.is_(consent))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["email", "nome", "mapa", "nascimento", "aceitou_novidades", "origem", "criado_em"])
    for r in q.order_by(ReadingLead.id).all():
        w.writerow([_csv_safe(v) for v in (r.email, r.name, r.kind, r.birth_date, r.marketing_consent, r.source or "",
                                           r.created_at.isoformat() if r.created_at else "")])
    return Response(buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="leads.csv"'})


def _csv_safe(value):
    """Evita injeção de fórmula ao abrir o CSV no Excel/Sheets."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def _lead_row(r: ReadingLead) -> dict:
    return {"id": r.id, "email": r.email, "name": r.name, "kind": r.kind, "birth_date": r.birth_date,
            "marketing_consent": bool(r.marketing_consent), "source": r.source, "email_sent": bool(r.email_sent),
            "confirmed_at": r.confirmed_at.isoformat() if r.confirmed_at else None,
            "created_at": r.created_at.isoformat() if r.created_at else None}
