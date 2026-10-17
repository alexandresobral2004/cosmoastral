"""Céu de cada período, calculado pela Swiss Ephemeris (app.services.ephemeris): posições, ingressos,
estações (retrógrado/direto), fases da Lua e aspectos exatos. Depois, a leitura por signo solar (casas).

Tudo é calculado em horário de Brasília; o texto que a IA recebe só traz o que está aqui.
"""
from datetime import date, datetime, timedelta, timezone
from itertools import combinations
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from app.services import ephemeris, moon_calendar
from app.services.astrology_calculator import ZODIAC_SIGNS
from app.services.horoscope.constants import AREA_HOUSES, HOUSE_THEMES, SIGN_NAMES

BRT = ZoneInfo("America/Sao_Paulo")
BODIES = [("Sol", "sun"), ("Lua", "moon"), ("Mercúrio", "mercury"), ("Vênus", "venus"), ("Marte", "mars"),
          ("Júpiter", "jupiter"), ("Saturno", "saturn"), ("Urano", "uranus"), ("Netuno", "neptune"),
          ("Plutão", "pluto")]
KEY = dict(BODIES)
ASPECTS = [("conjunção", 0), ("sextil", 60), ("quadratura", 90), ("trígono", 120), ("oposição", 180)]
EXACT_ORB = 1.0  # aspecto só entra no resumo do período se ficar a menos de 1° do exato
MAX_ASPECTS = {"DIARIO": 6, "SEMANAL": 8, "MENSAL": 10}


def window(period: str, ref: date) -> Dict[str, Any]:
    """Janela do período que contém `ref` e a chave que identifica a edição (única por período)."""
    if period == "DIARIO":
        start, end, key = ref, ref, ref.isoformat()
        label = ref.strftime("%d/%m/%Y")
    elif period == "SEMANAL":
        start = ref - timedelta(days=ref.weekday())
        end = start + timedelta(days=6)
        iso = start.isocalendar()
        key, label = f"{iso[0]}-W{iso[1]:02d}", f"{start.strftime('%d/%m')} a {end.strftime('%d/%m/%Y')}"
    elif period == "MENSAL":
        start = ref.replace(day=1)
        end = (start.replace(year=start.year + 1, month=1) if start.month == 12
               else start.replace(month=start.month + 1)) - timedelta(days=1)
        key, label = start.strftime("%Y-%m"), start.strftime("%m/%Y")
    else:
        raise ValueError(f"período inválido: {period}")
    return {"period": period, "start": start, "end": end, "key": key, "label": label}


def _utc_noon(d: date) -> datetime:
    """Meio-dia de Brasília como UTC ingênuo (formato que a efeméride espera)."""
    return datetime(d.year, d.month, d.day, 12, tzinfo=BRT).astimezone(timezone.utc).replace(tzinfo=None)


def _sign(lon: float) -> str:
    return ZODIAC_SIGNS[int(lon // 30) % 12]


def _days(start: date, end: date) -> List[date]:
    return [start + timedelta(days=i) for i in range((end - start).days + 1)]


def positions_at(d: date) -> List[Dict[str, Any]]:
    when = _utc_noon(d)
    out = []
    for name, key in BODIES:
        lon = ephemeris.longitude(key, when)
        out.append({"planeta": name, "signo": _sign(lon), "grau": int(lon % 30), "longitude": lon,
                    "retrogrado": name not in ("Sol", "Lua") and ephemeris.is_retrograde(key, when)})
    return out


def _fmt(d: date) -> str:
    return d.strftime("%d/%m")


def events(start: date, end: date) -> Dict[str, List[Dict[str, Any]]]:
    """Ingressos, estações e aspectos exatos dentro da janela, varrendo dia a dia (meio-dia de Brasília)."""
    days = _days(start - timedelta(days=1), end)
    pos = {d: {p["planeta"]: p for p in positions_at(d)} for d in days}
    ingressos, estacoes, best = [], [], {}
    for prev, cur in zip(days, days[1:]):
        for name, _ in BODIES:
            a, b = pos[prev][name], pos[cur][name]
            if name != "Lua" and a["signo"] != b["signo"]:
                ingressos.append({"planeta": name, "de": a["signo"], "para": b["signo"], "data": _fmt(cur)})
            if name not in ("Sol", "Lua") and a["retrogrado"] != b["retrogrado"]:
                estacoes.append({"planeta": name, "data": _fmt(cur),
                                 "evento": "fica retrógrado" if b["retrogrado"] else "volta a andar direto"})
    for d in days[1:]:
        for (an, _), (bn, _) in combinations(BODIES, 2):
            if "Lua" in (an, bn) and (end - start).days > 0:
                continue  # a Lua passa por todos os aspectos em dias: só vale no diário
            diff = abs(pos[d][an]["longitude"] - pos[d][bn]["longitude"]) % 360
            angle = min(diff, 360 - diff)
            for asp, exact in ASPECTS:
                gap = abs(angle - exact)
                if gap <= EXACT_ORB:
                    key = (an, bn, asp)
                    if key not in best or gap < best[key]["orbe"]:
                        best[key] = {"a": an, "b": bn, "aspecto": asp, "data": _fmt(d), "orbe": round(gap, 2)}
                    break
    aspectos = sorted(best.values(), key=lambda x: x["orbe"])
    return {"ingressos": ingressos, "estacoes": estacoes, "aspectos": aspectos}


def moon_events(start: date, end: date) -> Dict[str, Any]:
    """Fases da Lua na janela e, no diário, o(s) signo(s) por onde ela passa."""
    start_utc = _utc_noon(start) - timedelta(hours=12)
    days = (end - start).days + 1
    phases = [{"fase": p["phase"], "quando": p["at"][:16].replace("T", " "), "signo": p["moon_sign"]}
              for p in moon_calendar.next_phases(start_utc, days=days)
              if p["at"][:10] <= end.isoformat()]
    out: Dict[str, Any] = {"fases": phases}
    if days == 1:
        out["signos_do_dia"] = [p["sign"] for p in moon_calendar.sign_passages(start_utc, days=1)]
    return out


def sky(period: str, ref: date) -> Dict[str, Any]:
    """Céu do período, igual para os 12 signos. A posição de referência é o início (meio-dia) da janela."""
    w = window(period, ref)
    base = positions_at(w["start"] if period != "MENSAL" else w["start"] + timedelta(days=14))
    ev = events(w["start"], w["end"])
    ev["aspectos"] = ev["aspectos"][:MAX_ASPECTS[period]]
    return {"periodo": period, "rotulo": w["label"], "chave": w["key"], "inicio": w["start"].isoformat(),
            "fim": w["end"].isoformat(), "posicoes": base, **ev, "lua": moon_events(w["start"], w["end"])}


def house(planet_sign: str, sun_sign: str) -> int:
    """Casa (1 a 12) que um signo ocupa para quem é do signo solar `sun_sign` (signos inteiros)."""
    return (SIGN_NAMES.index(planet_sign) - SIGN_NAMES.index(sun_sign)) % 12 + 1


def for_sign(shared: Dict[str, Any], sign: str) -> Dict[str, Any]:
    """Leitura do céu do período para o signo solar: a casa de cada astro e o tema dela."""
    def casa(s: str) -> Dict[str, Any]:
        n = house(s, sign)
        return {"casa": n, "tema_da_casa": HOUSE_THEMES[n]}

    pos = [{"planeta": p["planeta"], "signo": p["signo"], "grau": p["grau"], "retrogrado": p["retrogrado"],
            **casa(p["signo"])} for p in shared["posicoes"]]
    ing = [{**i, "casa_nova": house(i["para"], sign), "tema_da_casa_nova": HOUSE_THEMES[house(i["para"], sign)]}
           for i in shared["ingressos"]]
    fases = [{**f, **casa(f["signo"])} for f in shared["lua"]["fases"]]
    lua = {"fases": fases}
    if "signos_do_dia" in shared["lua"]:
        lua["signos_do_dia"] = [{"signo": s, **casa(s)} for s in shared["lua"]["signos_do_dia"]]
    return {"signo_solar": sign, "periodo": shared["periodo"], "rotulo": shared["rotulo"], "posicoes": pos,
            "ingressos": ing, "estacoes": shared["estacoes"], "aspectos": shared["aspectos"], "lua": lua,
            "foco_por_area": {a: {"casas": h, "temas": [HOUSE_THEMES[n] for n in h]} for a, h in AREA_HOUSES.items()}}
