"""
Orientação diária: junta ciclos numerológicos, céu do dia e trânsitos sobre o mapa natal,
pontua os temas e escreve o texto (IA com validação, ou modelo em código). Guarda por dia.
"""
import hashlib
import json
import logging
from datetime import date, datetime, time
from typing import Any, Callable, Dict, List, Optional
from zoneinfo import ZoneInfo

from app.services import daily_guidance_text as gtext
from app.services import daily_dashboard, daily_scoring, numerology_cycles

logger = logging.getLogger(__name__)

DEFAULT_TZ = "America/Sao_Paulo"
EXACT_ANGLE = {"conjunção": 0, "sextil": 60, "quadratura": 90, "trígono": 120, "oposição": 180}
ORB_MAX = 8.0


def today_for(tz_name: str = DEFAULT_TZ) -> date:
    return datetime.now(ZoneInfo(tz_name)).date()


def _parse_day(value: Any) -> Optional[date]:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value:
        return datetime.fromisoformat(value.split("T")[0]).date()
    return None


def estimate_orb(transit: Dict[str, Any], target: date) -> Optional[float]:
    """Estima o orbe pela posição do dia dentro da janela do trânsito (centro = exato)."""
    start, end = _parse_day(transit.get("start_date")), _parse_day(transit.get("end_date"))
    if not start or not end or end <= start:
        return None
    half = (end - start).days / 2
    mid = start.toordinal() + half
    return round(min(ORB_MAX, ORB_MAX * abs(target.toordinal() - mid) / half), 2)


def active_transits(raw: List[Dict[str, Any]], target: date) -> List[Dict[str, Any]]:
    out = []
    for t in raw:
        start, end = _parse_day(t.get("start_date")), _parse_day(t.get("end_date"))
        if not start or not end or not (start <= target <= end) or t.get("aspect_type") not in EXACT_ANGLE:
            continue
        out.append({"planet": t.get("planet"), "aspect_type": t["aspect_type"],
                    "natal_point": t.get("natal_point"), "orb": estimate_orb(t, target)})
    return out


def assemble_payload(birth_date: date, target: date, sky: Dict[str, Any],
                     transits: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Parte pura (sem efemérides): ciclos + pontuação + céu."""
    cycles = numerology_cycles.daily_cycles(birth_date, target)
    scored = daily_scoring.score_day(cycles, sky, transits)
    return {
        "date": target.isoformat(),
        "personal": {"year": cycles["year"]["number"], "month": cycles["month"]["number"],
                     "day": cycles["day"]["number"], "universal_day": cycles["universal_day"]["number"]},
        "sky": sky,
        **scored,
    }


def collect_sky(birth_chart, target: date) -> Dict[str, Any]:
    """Céu do dia para o local do mapa: Lua (signo, fase) e Lua fora de curso."""
    from app.services.daily_info_calculator import get_daily_info
    from app.services.moon_void_calculator import calculate_moon_void_of_course

    from app.services.fast_transits import NOON_UTC_HOUR
    from app.services.retrograde import is_retrograde

    noon = datetime.combine(target, time(12, 0))  # hora local do mapa
    info = get_daily_info(latitude=birth_chart.latitude, longitude=birth_chart.longitude, target_date=noon)
    void = calculate_moon_void_of_course(check_date=noon, latitude=birth_chart.latitude,
                                         longitude=birth_chart.longitude)
    ends = void.get("void_end")
    try:
        mercury_retro = is_retrograde("mercury", datetime.combine(target, time(NOON_UTC_HOUR, 0)))
    except Exception as e:  # sem efemérides: segue como direto, sem derrubar a leitura
        logger.warning("Não foi possível calcular Mercúrio retrógrado: %s", e)
        mercury_retro = False
    return {
        "moon_sign": info.get("moon_sign"),
        "moon_phase": info.get("moon_phase"),
        "void_of_course": {"active": bool(void.get("is_void")),
                           "ends_at": ends.strftime("%H:%M") if ends else None},
        "mercury_retrograde": mercury_retro,
    }


def collect_raw_transits(birth_chart, months_ahead: int = 1) -> List[Dict[str, Any]]:
    from app.services.transits_calculator import calculate_future_transits
    return calculate_future_transits(
        birth_date=birth_chart.birth_date, birth_time=birth_chart.birth_time,
        latitude=birth_chart.latitude, longitude=birth_chart.longitude,
        months_ahead=months_ahead, max_transits=30)


def collect_fast_transits(birth_chart, target: date) -> List[Dict[str, Any]]:
    """Sol, Lua e planetas rápidos sobre o mapa natal; falha aqui não derruba a leitura."""
    from app.services.fast_transits import fast_transits
    try:
        return fast_transits(birth_chart, target)
    except Exception as e:
        logger.warning("Trânsitos rápidos indisponíveis: %s", e)
        return []


def collect_transits(birth_chart, target: date) -> List[Dict[str, Any]]:
    return active_transits(collect_raw_transits(birth_chart), target) + collect_fast_transits(birth_chart, target)


def week_overview(birth_chart, start: date, days: int = 7) -> List[Dict[str, Any]]:
    """Notas dos próximos dias (sem texto de IA): um cálculo de trânsitos lentos para o período todo."""
    from datetime import timedelta
    raw = collect_raw_transits(birth_chart, months_ahead=days // 30 + 1)
    birth = _parse_day(birth_chart.birth_date)
    out = []
    for i in range(days):
        day = start + timedelta(days=i)
        payload = assemble_payload(birth, day, collect_sky(birth_chart, day),
                                   active_transits(raw, day) + collect_fast_transits(birth_chart, day))
        out.append({"date": payload["date"], "personal_day": payload["personal"]["day"],
                    "moon_sign": payload["sky"]["moon_sign"], "moon_phase": payload["sky"]["moon_phase"],
                    "themes": payload["themes"], "labels": payload["labels"],
                    "void_of_course": payload["sky"]["void_of_course"],
                    "convergences": payload["convergences"]})
    return out


def input_hash(payload: Dict[str, Any]) -> str:
    base = json.dumps({"p": payload, "v": gtext.TEMPLATE_VERSION}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(base.encode()).hexdigest()


def write_text(payload: Dict[str, Any], generate: Optional[Callable[..., str]],
               verify: Optional[Callable[[str, str], Optional[bool]]] = None) -> Dict[str, Any]:
    if generate:
        text = gtext.ai_text(payload, generate, verify=verify)
        if text:
            return text
    return gtext.fallback_text(payload)


def get_guidance(db, user_id: int, birth_chart, target: date,
                 generate: Optional[Callable[..., str]] = None,
                 verify: Optional[Callable[[str, str], Optional[bool]]] = None) -> Dict[str, Any]:
    """Devolve a orientação do dia, refazendo só se os dados ou a versão do texto mudaram."""
    from app.models.database import DailyGuidance

    sky = collect_sky(birth_chart, target)
    transits = collect_transits(birth_chart, target)
    payload = assemble_payload(_parse_day(birth_chart.birth_date), target, sky, transits)
    # Painel: fica fora do payload e do hash, para não regenerar o texto da IA a cada variação de grau
    block = daily_dashboard.dashboard_block(payload["themes"], payload["sky"], daily_dashboard.collect_planets(target))
    h = input_hash(payload)

    row = db.query(DailyGuidance).filter_by(user_id=user_id, date=payload["date"]).first()
    if row and row.input_hash == h:
        return {**payload, "texto": json.loads(row.texto), "helpful": row.helpful, "dashboard": block}

    texto = write_text(payload, generate, verify)
    if row:
        row.input_hash, row.payload, row.texto = h, json.dumps(payload, ensure_ascii=False), \
            json.dumps(texto, ensure_ascii=False)
    else:
        row = DailyGuidance(user_id=user_id, date=payload["date"], input_hash=h,
                            payload=json.dumps(payload, ensure_ascii=False),
                            texto=json.dumps(texto, ensure_ascii=False))
        db.add(row)
    db.commit()
    return {**payload, "texto": texto, "helpful": row.helpful, "dashboard": block}
