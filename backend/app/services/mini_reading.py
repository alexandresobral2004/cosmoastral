"""Mini mapas gratuitos do blog (astral e numerológico): puro, sem rede e sem IA.

Os textos vêm só da base curada (local_knowledge_base e livro de numerologia), então o custo de IA é
zero e não há invenção. O e-mail escapa todo texto vindo do usuário.
"""
import html
from datetime import datetime
from typing import Dict, List, Optional

from app.core.config import settings
from app.services import numerology_report as N
from app.services.local_knowledge_base import LocalKnowledgeBase

def site() -> str:
    return settings.SITE_URL.rstrip("/")


# O que a versão completa tem a mais, só com recursos que existem no sistema.
FULL_VERSION = {
    "ASTRAL": [
        "Mapa astral completo: todos os planetas, casas e aspectos, com a roda do seu mapa",
        "Interpretação detalhada de cada posição, não só Sol, Lua e Ascendente",
        "Revolução Solar e Guia do ano: o que o seu ano pede, mês a mês",
        "Sinastria: a comparação do seu mapa com o de outra pessoa",
        "Orientação do dia por e-mail ou notificação, de acordo com o seu mapa",
    ],
    "NUMEROLOGIA": [
        "Relatório numerológico completo: ciclos, desafios e realizações, com a idade de cada fase",
        "Mapa em grade e as origens kármicas, além de Destino, Expressão e Motivação",
        "Ano pessoal e os períodos que você está vivendo",
        "Mapa astral completo e Biorritmos no mesmo lugar",
        "Orientação do dia por e-mail ou notificação, de acordo com o seu mapa",
    ],
}
_KB = LocalKnowledgeBase()


def build_astral(chart: Dict, has_time: bool) -> List[Dict]:
    """Sol, Lua e (só com hora de nascimento) Ascendente. Itens: {titulo, signo, texto}."""
    items = [
        ("Sol", "Seu Sol", chart.get("sun_sign")),
        ("Lua", "Sua Lua", chart.get("moon_sign")),
    ]
    if has_time:
        items.append(("Ascendente", "Seu Ascendente", chart.get("ascendant_sign")))
    out = []
    for planeta, titulo, signo in items:
        if not signo or signo not in _KB.signs:
            continue
        sign = _KB.signs[signo]
        base = _KB.planets.get(planeta, {}).get("essence", "")
        texto = (f"{base} Em {signo} ({sign['element']}, {sign['modality']}), as palavras-chave são "
                 f"{sign['keywords']}. Você busca {sign['needs']}. Atenção para {sign['shadow']}.")
        out.append({"titulo": titulo, "signo": signo, "texto": texto.strip()})
    return out


def astral_notes(has_time: bool) -> List[str]:
    if has_time:
        return []
    return ["Sem a hora de nascimento não calculamos o Ascendente, e a Lua pode ter mudado de signo "
            "naquele dia. No mapa completo você informa a hora e tudo fica exato."]


def build_numerology(full_name: str, birth_date: datetime) -> List[Dict]:
    """Caminho do Destino, Expressão e Motivação, com as palavras-chave e os pontos fortes do livro."""
    m = N.calculate_map(full_name, birth_date)
    out = []
    for titulo, numero in (("Caminho do Destino", m["caminho_do_destino"]),
                           ("Expressão", m["expressao"]),
                           ("Motivação", m["motivacao"])):
        blocos = {b["tipo"]: b["texto"] for b in N.vibration_blocks(numero)}
        texto = " ".join(t for t in (blocos.get("palavras"), blocos.get("positivo")) if t)
        out.append({"titulo": titulo, "numero": numero, "texto": texto})
    return out


def render_email(kind: str, name: str, items: List[Dict], notes: Optional[List[str]] = None) -> tuple:
    """(assunto, html). Nome e textos passam por escape."""
    esc = html.escape
    primeiro = esc(name.strip().split()[0]) if name.strip() else ""
    astral = kind == "ASTRAL"
    assunto = "Seu mini mapa astral — CosmoAstral" if astral else "Seu mini mapa numerológico — CosmoAstral"
    blocos = "".join(
        f'<h3 style="margin:22px 0 4px;color:#2a1b4d">{esc(i["titulo"])}: '
        f'{esc(str(i["signo"] if astral else i["numero"]))}</h3>'
        f'<p style="margin:0;color:#333">{esc(i["texto"])}</p>'
        for i in items
    )
    avisos = "".join(f'<p style="background:#fff4d6;padding:10px 12px;border-radius:10px">{esc(n)}</p>'
                     for n in (notes or []))
    cta = f"{site()}/login"
    vantagens = "".join(f'<li style="margin:6px 0">{esc(v)}</li>' for v in FULL_VERSION[kind])
    completa = f"""<div style="margin-top:28px;padding:18px 20px;background:#f6f2ff;border-radius:14px">
<h2 style="margin:0 0 6px;font-size:18px;color:#2a1b4d">Isto é só uma amostra grátis</h2>
<p style="margin:0 0 8px">Este e-mail mostra o começo do seu mapa. A versão completa fica disponível para quem assina o CosmoAstral, e inclui:</p>
<ul style="margin:0;padding-left:20px;color:#333">{vantagens}</ul></div>"""
    corpo = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"></head>
<body style="font-family:Arial,sans-serif;line-height:1.6;color:#333;margin:0;padding:0;background:#f6f2ff">
<div style="max-width:600px;margin:0 auto;padding:24px;background:#fff">
<h1 style="color:#2a1b4d;font-size:22px">{'Seu mini mapa astral' if astral else 'Seu mini mapa numerológico'}</h1>
<p>Olá{', ' + primeiro if primeiro else ''}! Aqui está o começo do seu mapa.</p>
{blocos}{avisos}
{completa}
<p style="margin-top:24px"><a href="{cta}" style="display:inline-block;background:#ff8904;color:#160f24;
font-weight:700;text-decoration:none;padding:12px 24px;border-radius:12px">Assinar e ver meu mapa completo</a></p>
<p style="font-size:13px;color:#6b7280;border-top:1px solid #e5e7eb;margin-top:28px;padding-top:14px">
Você recebeu este e-mail porque pediu o mini mapa no blog CosmoAstral. Conteúdo de autoconhecimento, não substitui
orientação profissional.</p>
</div></body></html>"""
    return assunto, corpo


def render_confirmation(name: str, url: str) -> tuple:
    """(assunto, html) do pedido de confirmação: o mapa só é enviado depois do clique."""
    esc = html.escape
    primeiro = esc(name.strip().split()[0]) if name.strip() else ""
    corpo = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"></head>
<body style="font-family:Arial,sans-serif;line-height:1.6;color:#333;margin:0;padding:0;background:#f6f2ff">
<div style="max-width:600px;margin:0 auto;padding:24px;background:#fff">
<h1 style="color:#2a1b4d;font-size:22px">Confirme seu e-mail para receber o mapa</h1>
<p>Olá{', ' + primeiro if primeiro else ''}! Alguém pediu um mini mapa grátis no blog CosmoAstral com este e-mail.</p>
<p>Para receber o mapa, confirme que foi você:</p>
<p style="margin-top:20px"><a href="{esc(url)}" style="display:inline-block;background:#ff8904;color:#160f24;
font-weight:700;text-decoration:none;padding:12px 24px;border-radius:12px">Confirmar e receber meu mapa</a></p>
<p style="font-size:13px;color:#6b7280;border-top:1px solid #e5e7eb;margin-top:28px;padding-top:14px">
Se não foi você, ignore esta mensagem: nada será enviado e você não receberá mais nada de nós.</p>
</div></body></html>"""
    return "Confirme seu e-mail para receber o mapa — CosmoAstral", corpo
