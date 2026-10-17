"""Redator do horóscopo: a IA escreve só a partir do céu calculado (sky.for_sign) e é barrada pelas travas.

Qualquer falha cai no texto-modelo, montado só com os dados calculados, que nunca fica vazio.
"""
import json
import re
from typing import Any, Callable, Dict, List, Optional

from app.core.config import settings
from app.services.daily_guidance_text import FATALIST
from app.services.horoscope.constants import ASK_WORDS, AREA_HOUSES, AREA_PLANETS, AREAS, HOUSE_THEMES, WORDS

KNOWN_ASTROS = ["Sol", "Lua", "Mercúrio", "Vênus", "Marte", "Júpiter", "Saturno", "Urano", "Netuno", "Plutão"]
MEDICAL_LEGAL_MONEY = re.compile(
    r"\b(doen[cç]a|sintoma|rem[eé]dio|diagn[oó]stic\w*|tratamento|advogad\w+|processo judicial|"
    r"investimento financeiro|investir (dinheiro|na bolsa|em a[cç][oõ]es)|a[cç][oõ]es da bolsa|empr[eé]stimo)\b",
    re.IGNORECASE)
CLICHES = re.compile(r"\b(no mundo atual|nos dias de hoje|[eé] fundamental|[eé] essencial|[eé] crucial|vale ressaltar|"
                     r"vale destacar|em suma|jornada|potencializar|alavancar|desbloquear|mergulhar|fique atento)\b",
                     re.IGNORECASE)
SIGNS_RE = r"\b(Áries|Touro|Gêmeos|Câncer|Leão|Virgem|Libra|Escorpião|Sagitário|Capricórnio|Aquário|Peixes)\b"

PERIOD_TEXT = {"DIARIO": "de hoje", "SEMANAL": "desta semana", "MENSAL": "deste mês"}

SYSTEM = """Você escreve o horóscopo {periodo} do blog CosmoAstral para o signo solar indicado, em português do Brasil, com tom acolhedor, direto e prático, para um leitor sem formação técnica.
Você recebe um JSON com o céu do período já calculado e a casa que cada astro ocupa para esse signo (horóscopo solar). Escreva SOMENTE a partir dele.

Regras obrigatórias:
- Cada astro só pode ser ligado ao «tema_da_casa» que o JSON dá para ele (por exemplo, o astro na casa 1 fala de «você e a sua forma de se apresentar», nunca de carreira). Não atribua a um astro o tema de outra casa.
- Cite apenas astros e signos que aparecem no JSON. Não invente trânsitos, datas, aspectos nem números. Quando citar uma data ou fase, use a que está no JSON.
- Tom de tendência e sugestão, nunca de certeza: «a tendência é», «pode ser um bom momento para», «vale observar». Zero fatalismo: nada de doença, acidente, perda, fracasso ou «dia ruim». Tensão vira «energia sobrando», «pouca paciência» ou «pede cuidado», sempre com uma saída prática.
- Sem conselho médico, financeiro ou jurídico (não fale de investir dinheiro, empréstimo nem processo). Em emoções, fale de autocuidado (pausa, conversa, sono, respiração), nunca de diagnóstico.
- Linguagem humanizada, sempre: escreva como um amigo próximo e atencioso conversando com você, e não como um relatório, um manual ou um robô. Fale com «você», com frases curtas e palavras do dia a dia. Comece reconhecendo o que a pessoa pode estar sentindo e só depois sugira algo. Traga em cada área um exemplo concreto do cotidiano (uma mensagem que fica sem resposta, uma reunião, um jantar em família, uma noite mal dormida), sem inventar fatos.
- Explique o astro pelo que ele significa na vida da pessoa («Vênus passa pela parte do seu mapa ligada ao romance e mexe com o jeito de dar e receber carinho»), e não liste astro, casa e grau como numa tabela. Nada de jargão solto nem de horóscopo genérico («o dia traz energia positiva»).
- Varie a abertura: nunca comece duas áreas do mesmo jeito (por exemplo, não abra todas com «Com Vênus na casa...»).
- Foque nas cinco áreas, nesta ordem, cada uma ancorada nas casas e nos astros indicados em «foco_por_area» e «posicoes»:
  amor (vida amorosa), trabalho, emocional (lado emocional), futuro (inclinações para os próximos passos e planos) e familia.
- Cada área tem de {minimo} a {maximo} palavras e traz uma ideia diferente das outras áreas. Não repita a mesma frase entre áreas.
- Proibido: «no mundo atual», «nos dias de hoje», «é fundamental», «é essencial» (nem «é importante» como muleta), «é crucial», «vale ressaltar», «vale destacar», «em suma», «jornada», «potencializar», «alavancar», «desbloquear», «mergulhar», «fique atento».
- «resumo»: o clima {periodo_de} em até 2 frases. «dica»: uma sugestão prática de uma frase.

Responda APENAS com JSON: {{"resumo": "", "dica": "", "areas": {{"amor": "", "trabalho": "", "emocional": "", "futuro": "", "familia": ""}}}}"""


def system_prompt(period: str) -> str:
    low, high = ASK_WORDS[period]
    nome = {"DIARIO": "diário", "SEMANAL": "semanal", "MENSAL": "mensal"}[period]
    return SYSTEM.format(periodo=nome, periodo_de=PERIOD_TEXT[period], minimo=low, maximo=high)


def user_prompt(facts: Dict[str, Any]) -> str:
    return "Céu do período para o signo " + facts["signo_solar"] + ":\n" + json.dumps(facts, ensure_ascii=False, sort_keys=True)


def joined(text: Dict[str, Any]) -> str:
    """Texto inteiro (resumo, dica e as cinco áreas), como o Jev o recebe."""
    return " ".join([text["resumo"], text["dica"]] + [text["areas"][a] for a in AREAS])


def _words(text: str) -> int:
    return len(text.split())


def check(data: Any, period: str, facts: Dict[str, Any]) -> Dict[str, Any]:
    """{"ok": texto limpo} ou {"reason": por que foi reprovado} (formato, tamanho, fatalismo, vocabulário)."""
    if not isinstance(data, dict) or not isinstance(data.get("areas"), dict):
        return {"reason": "a resposta não tem o campo «areas»"}
    areas = data["areas"]
    for a in AREAS:
        if not isinstance(areas.get(a), str) or not areas[a].strip():
            return {"reason": f"falta a área «{a}»"}
    resumo, dica = data.get("resumo"), data.get("dica")
    if not isinstance(resumo, str) or not resumo.strip() or not isinstance(dica, str) or not dica.strip():
        return {"reason": "falta «resumo» ou «dica»"}
    low, high = WORDS[period]
    for a in AREAS:
        n = _words(areas[a])
        if not low <= n <= high:
            return {"reason": f"a área «{a}» tem {n} palavras; precisa ter de {low} a {high}"}
    aberturas = [" ".join(areas[a].lower().split()[:2]) for a in AREAS]
    if any(aberturas.count(x) >= 3 for x in aberturas):
        return {"reason": "três ou mais áreas começam do mesmo jeito; varie a abertura de cada uma"}
    if _words(resumo) > 60 or _words(dica) > 40:
        return {"reason": "«resumo» (até 60 palavras) ou «dica» (até 40) ficou longo"}
    whole = " ".join([resumo, dica] + [areas[a] for a in AREAS])
    for name, rx in (("fatalismo", FATALIST), ("conselho médico, financeiro ou jurídico", MEDICAL_LEGAL_MONEY),
                     ("expressão proibida", CLICHES)):
        if (m := rx.search(whole)):
            return {"reason": f"{name}: «{m.group(0)}»"}
    raw = json.dumps(facts, ensure_ascii=False)
    for astro in KNOWN_ASTROS:  # astro que não está no céu calculado = invenção
        if astro not in raw and re.search(rf"\b{astro}\b", whole):
            return {"reason": f"cita {astro}, que não está nos dados"}
    allowed_signs = set(re.findall(SIGNS_RE, raw))
    for sign in re.findall(SIGNS_RE, whole):
        if sign not in allowed_signs:
            return {"reason": f"cita o signo {sign}, que não está nos dados"}
    return {"ok": {"resumo": resumo.strip(), "dica": dica.strip(), "areas": {a: areas[a].strip() for a in AREAS}}}


def validate(data: Any, period: str, facts: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Devolve o texto limpo ou None se for reprovado."""
    return check(data, period, facts).get("ok")


def parse_json(raw: str) -> Optional[Dict[str, Any]]:
    match = re.search(r"\{.*\}", raw or "", re.DOTALL)
    try:
        return json.loads(match.group(0)) if match else None
    except ValueError:
        return None


def ai_text(facts: Dict[str, Any], period: str, generate: Callable[..., str], verify: Optional[Callable] = None,
            attempts: int = 3) -> Optional[Dict[str, Any]]:
    """`generate` é provider.generate_text; `verify(texto, dados)` (o Jev) é opcional e devolve False para reprovar.

    Cada reprovação volta para a IA como correção na tentativa seguinte.
    """
    prompt = user_prompt(facts)
    extra = {"model": settings.BLOG_MODEL} if settings.BLOG_MODEL else {}
    feedback = ""
    for _ in range(attempts):
        try:
            data = parse_json(generate(system_prompt=system_prompt(period), user_prompt=prompt + feedback,
                                       temperature=0.5, max_tokens=1500, **extra))
            result = check(data, period, facts)
        except Exception as e:
            result = {"reason": f"erro ao gerar: {type(e).__name__}"}
        clean = result.get("ok")
        if not clean:
            feedback = f"\n\nA resposta anterior foi recusada: {result['reason']}. Corrija e responda de novo só com o JSON."
            continue
        verdict = verify(joined(clean), prompt) if verify else None
        if verdict is False:  # reprovado pelo Jev: tenta de novo
            feedback = ("\n\nA resposta anterior foi recusada na conferência: algum trecho vai além dos dados ou soa "
                        "como certeza ou fatalismo. Reescreva só com o que está nos dados, em tom de tendência.")
            continue
        # None (Jev fora do ar) volta como não conferido: a edição ficará como rascunho
        return {**clean, "gerado_por": "ia", "verificado_por_jev": verdict is True}
    return None


# ------------------------------------------------------------------ texto-modelo (sem IA)

RETRO = ", em movimento retrógrado (um convite a rever antes de decidir)"
PLANET_LINE = {
    "amor": {"Vênus": "Vênus está passando pelo setor do seu mapa ligado a {tema}{retro}, e isso toca no seu jeito de dar e receber carinho.",
             "Marte": "Marte está no setor ligado a {tema}{retro}, e isso pode acender a vontade de tomar a iniciativa no amor."},
    "trabalho": {"Saturno": "Saturno está no setor ligado a {tema}{retro} e pede constância e prazos realistas.",
                 "Marte": "Marte está no setor ligado a {tema}{retro} e dá disposição para agir.",
                 "Mercúrio": "Mercúrio está no setor ligado a {tema}{retro} e favorece conversas, e-mails e combinados.",
                 "Sol": "O Sol ilumina o setor ligado a {tema}{retro}, justamente onde você quer ser visto."},
    "emocional": {"Lua": "A Lua passa pelo setor ligado a {tema}{retro} e mostra como você anda se sentindo por dentro.",
                  "Netuno": "Netuno está no setor ligado a {tema}{retro} e deixa a sensibilidade e a imaginação mais abertas."},
    "futuro": {"Júpiter": "Júpiter está no setor ligado a {tema}{retro} e amplia a confiança para olhar mais longe.",
               "Urano": "Urano está no setor ligado a {tema}{retro} e traz ideias novas e vontade de mudar a rota.",
               "Saturno": "Saturno está no setor ligado a {tema}{retro} e ajuda a transformar planos em passos concretos."},
    "familia": {"Lua": "A Lua passa pelo setor ligado a {tema}{retro} e fala de acolhimento e das necessidades de casa.",
                "Vênus": "Vênus está no setor ligado a {tema}{retro} e traz carinho e mais harmonia ao convívio."},
}
ACTION = {
    "amor": "Que tal um gesto simples de atenção hoje, como uma mensagem sem motivo? Se for conversar sobre a relação, espere um momento calmo.",
    "trabalho": "Escolha uma prioridade, termine o que está pendente e confirme os combinados por escrito, para ficar tudo claro.",
    "emocional": "Reserve alguns minutos para respirar e anotar como você está. Dar nome ao que sente ajuda a decidir com mais calma.",
    "futuro": "Escreva um próximo passo pequeno para um plano que importa para você e dê o primeiro hoje, sem pressa.",
    "familia": "Combine uma refeição ou uma conversa sem pressa com quem mora com você ou com quem você ama.",
}


def _by_planet(facts: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {p["planeta"]: p for p in facts["posicoes"]}


def fallback_text(facts: Dict[str, Any], period: str) -> Dict[str, Any]:
    """Texto-modelo montado só com os dados calculados (astro, casa e tema da casa)."""
    by = _by_planet(facts)
    quando = PERIOD_TEXT[period]
    areas: Dict[str, str] = {}
    for area in AREAS:
        # só um astro que está de fato nas casas da área puxa o texto; senão, diz com franqueza que a área está calma
        planet = next((p for p in AREA_PLANETS[area]
                       if p in PLANET_LINE[area] and p in by and by[p]["casa"] in AREA_HOUSES[area]), None)
        if planet:
            p = by[planet]
            lead = PLANET_LINE[area][planet].format(tema=p["tema_da_casa"], retro=RETRO if p["retrogrado"] else "")
        else:
            temas = " e ".join(HOUSE_THEMES[n] for n in AREA_HOUSES[area][:2])
            lead = (f"Nenhum dos astros que mais mexem com {AREA_TITLES_LOWER[area]} passa {quando} pelo setor do seu mapa "
                    f"ligado a {temas}, então o ritmo aqui segue tranquilo.")
        areas[area] = f"{lead} {ACTION[area]}"
    sol = by["Sol"]
    resumo = (f"Para {facts['signo_solar']}, o Sol está no setor do mapa ligado a {sol['tema_da_casa']}: "
              f"é daí que vem o tom {quando}.")
    return {"resumo": resumo, "dica": "Escolha uma única prioridade e cuide dela com calma, sem se cobrar demais.", "areas": areas,
            "gerado_por": "modelo", "verificado_por_jev": False}


AREA_TITLES_LOWER = {"amor": "vida amorosa", "trabalho": "trabalho", "emocional": "lado emocional",
                     "futuro": "inclinações para o futuro", "familia": "família"}
