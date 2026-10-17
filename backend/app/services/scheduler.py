"""Agendador interno: e-mail e horóscopo da manhã (todo dia, 10h UTC = 7h em Brasília) e robô de artigos (segunda, 10h UTC).

É uma thread leve, sem dependência nova. Ligue SCHEDULER_ENABLED em UMA instância só. As duas tarefas são
idempotentes (o e-mail guarda o último envio por usuário; o robô olha a última rodada), então um reinício
no meio do dia não duplica nada.
"""
from datetime import datetime, timezone
from typing import Callable, Optional
import threading
import time

from app.core.config import settings

RUN_HOUR_UTC = 10
TICK_SECONDS = 60


def due_jobs(now: datetime, done: dict) -> list:
    """Quais tarefas devem rodar agora. `done` guarda a data (AAAA-MM-DD) da última execução de cada uma."""
    if now.hour < RUN_HOUR_UTC:
        return []
    today = now.strftime("%Y-%m-%d")
    jobs = []
    if done.get("daily_email") != today:
        jobs.append("daily_email")
    if done.get("daily_push") != today:
        jobs.append("daily_push")
    if done.get("horoscope") != today:  # diário, semanal e mensal: a própria rotina só cria o que falta
        jobs.append("horoscope")
    if now.weekday() == 0 and done.get("blog_round") != today:
        jobs.append("blog_round")
    return jobs


def run_daily_email_job() -> None:
    from app.core.database import SessionLocal
    from app.services import jev_service
    from app.services.ai_provider_service import get_ai_provider
    from app.services.daily_email_service import run_daily_emails
    from app.services.daily_guidance_service import get_guidance, today_for
    from app.services.email_service import send_email

    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    verify = jev_service.check_daily_text if jev_service.enabled() else None
    db = SessionLocal()
    try:
        result = run_daily_emails(db, today_for(), lambda d, uid, chart, day: get_guidance(d, uid, chart, day, generate, verify), send_email)
        print(f"[SCHEDULER] E-mail da manhã: {result}")
    finally:
        db.close()


def run_blog_round_job() -> None:
    from app.core.database import SessionLocal
    from app.services.ai_provider_service import get_ai_provider
    from app.services.blog import pipeline

    provider = get_ai_provider()
    if not provider or not provider.is_available():
        print("[SCHEDULER] Robô de artigos: nenhum provedor de IA configurado")
        return
    db = SessionLocal()
    try:
        result = pipeline.run_round(db, provider.generate_text, trigger="agendada")
        print(f"[SCHEDULER] Robô de artigos: {result.get('skipped') or len(result.get('created', []))} ")
    finally:
        db.close()


def run_horoscope_job() -> None:
    from app.core.database import SessionLocal
    from app.services import jev_service
    from app.services.ai_provider_service import get_ai_provider
    from app.services.daily_guidance_service import today_for
    from app.services.horoscope import pipeline

    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    verify = jev_service.check_horoscope  # sem o aval do Jev a edição fica como rascunho
    db = SessionLocal()
    try:
        print(f"[SCHEDULER] Horóscopo: {pipeline.run_all(db, today_for(), generate, verify)}")
    finally:
        db.close()


def run_daily_push_job() -> None:
    from app.core.database import SessionLocal
    from app.services import jev_service, push_service
    from app.services.ai_provider_service import get_ai_provider
    from app.services.daily_guidance_service import get_guidance, today_for

    if not push_service.enabled():
        return
    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    verify = jev_service.check_daily_text if jev_service.enabled() else None
    db = SessionLocal()
    try:
        result = push_service.run_daily_push(db, today_for(), lambda d, uid, chart, day: get_guidance(d, uid, chart, day, generate, verify))
        print(f"[SCHEDULER] Push da manhã: {result}")
    finally:
        db.close()


JOBS = {"daily_email": run_daily_email_job, "daily_push": run_daily_push_job, "horoscope": run_horoscope_job,
        "blog_round": run_blog_round_job}


def _loop(stop: threading.Event, jobs: dict, now_fn: Callable[[], datetime]) -> None:
    done: dict = {}
    while not stop.is_set():
        now = now_fn()
        for name in due_jobs(now, done):
            done[name] = now.strftime("%Y-%m-%d")  # marca antes: uma falha não vira laço de tentativas por minuto
            try:
                jobs[name]()
            except Exception as e:
                print(f"[SCHEDULER] Falha em {name}: {type(e).__name__}: {e}")
        stop.wait(TICK_SECONDS)


_stop: Optional[threading.Event] = None


def start(jobs: dict = None, now_fn: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> Optional[threading.Event]:
    global _stop
    if not settings.SCHEDULER_ENABLED or _stop is not None:
        return None
    _stop = threading.Event()
    threading.Thread(target=_loop, args=(_stop, jobs or JOBS, now_fn), name="scheduler", daemon=True).start()
    print("[SCHEDULER] Ligado (e-mail, push e horóscopo da manhã, robô de artigos; 10h UTC)")
    return _stop


def stop() -> None:
    global _stop
    if _stop:
        _stop.set()
        _stop = None
