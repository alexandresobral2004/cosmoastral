"""Temas perenes (guias) e roteiro dos dados da semana. A IA só desenvolve o que está no roteiro."""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

# Cada roteiro traz só fatos de manual da tradição; a IA os explica, não acrescenta outros.
TOPICS: List[Dict[str, str]] = [
    {"key": "caminho-de-vida", "title": "Número do Caminho de Vida",
     "brief": "Na numerologia pitagórica, o Caminho de Vida resulta da soma da data de nascimento (dia, mês e ano) reduzida a um dígito de 1 a 9, ou mantida nos números mestres 11, 22 e 33. Exemplo: 15/08/1990 soma 1+5+0+8+1+9+9+0 = 33, número mestre que se mostra junto do reduzido 6. Tradicionalmente: 1 liga-se à iniciativa e à independência; 2 à cooperação e sensibilidade; 3 à comunicação e criatividade; 4 à estrutura e disciplina; 5 à mudança e liberdade; 6 ao cuidado e à responsabilidade; 7 à análise e à introspecção; 8 à realização e ao trabalho com recursos; 9 à compaixão e ao encerramento de ciclos. É um símbolo para reflexão, não destino."},
    {"key": "ano-pessoal", "title": "Ano Pessoal na numerologia",
     "brief": "O Ano Pessoal soma o dia e o mês de nascimento ao ano corrente e reduz a um dígito. Na numerologia, forma ciclos de 9 anos: o 1 abre um ciclo e o 9 o encerra. Em 1º de janeiro o número muda. Associações tradicionais: 1 começos; 2 parcerias e paciência; 3 expressão; 4 base e organização; 5 mudanças; 6 família e compromissos; 7 estudo e pausa; 8 conquistas materiais; 9 balanço e desapego. Serve como tema de reflexão do ano, sem previsão de fatos."},
    {"key": "lua-nova-e-cheia", "title": "Lua Nova e Lua Cheia: como a astrologia lê cada fase",
     "brief": "O ciclo sinódico da Lua dura cerca de 29,5 dias e é medido pela distância angular entre Sol e Lua. Na Lua Nova a distância é zero grau (conjunção); no Quarto Crescente, 90 graus; na Lua Cheia, 180 graus (oposição); no Quarto Minguante, 270 graus. Na tradição astrológica, a Lua Nova simboliza começos e intenções; o crescente, ação e construção; a cheia, culminância e percepção; o minguante, revisão e soltar o que não serve. O calendário muda a cada ano e pode ser consultado no CosmoAstral."},
    {"key": "mercurio-retrogrado", "title": "Mercúrio retrógrado: o que é e o que não é",
     "brief": "Retrogradação é um efeito de perspectiva: vista da Terra, um planeta parece andar para trás no céu por um tempo, porque a Terra o ultrapassa ou é ultrapassada em sua órbita. Mercúrio faz isso cerca de três a quatro vezes por ano, por aproximadamente três semanas cada vez. Na astrologia, Mercúrio simboliza comunicação, raciocínio e deslocamentos, e o período retrógrado é associado a revisar, reler e reorganizar. Não há evidência científica de que equipamentos falhem por causa disso; a leitura é simbólica e serve para planejar com mais cuidado."},
    {"key": "sol-lua-ascendente", "title": "Sol, Lua e Ascendente: o trio principal do mapa astral",
     "brief": "O signo solar é o signo em que o Sol estava no nascimento e, na astrologia, simboliza a identidade e a vitalidade. O signo lunar indica a Lua no nascimento e simboliza emoções e necessidades; a Lua muda de signo a cada dois dias e meio, aproximadamente. O Ascendente é o signo que subia no horizonte leste no instante e no local do nascimento e simboliza a forma de se apresentar ao mundo; por depender da hora exata, muda em torno de 4 minutos de tempo a cada grau. Por isso a hora de nascimento importa para o mapa."},
    {"key": "casas-astrologicas", "title": "As 12 casas do mapa astral",
     "brief": "As casas dividem o céu visto do local de nascimento em 12 setores que representam áreas da vida. Tradicionalmente: casa 1 identidade; 2 recursos; 3 comunicação; 4 lar e raízes; 5 criatividade e prazer; 6 rotina e saúde do cotidiano; 7 relações; 8 transformações e recursos compartilhados; 9 estudos e viagens; 10 carreira e vocação; 11 amizades e projetos coletivos; 12 recolhimento e inconsciente. Há vários sistemas de divisão; o CosmoAstral usa Placidus na roda do mapa. A leitura é simbólica."},
    {"key": "aspectos-astrologicos", "title": "Aspectos astrológicos: conjunção, trígono, quadratura e oposição",
     "brief": "Aspectos são ângulos entre dois astros no mapa. Conjunção: 0 grau, astros que se fundem. Sextil: 60 graus, cooperação. Quadratura: 90 graus, atrito que pede ação. Trígono: 120 graus, fluidez. Oposição: 180 graus, polaridade que pede equilíbrio. A margem de tolerância se chama orbe; quanto menor, mais forte o aspecto. Aspecto é aplicativo quando os astros se aproximam do ângulo exato e separativo quando se afastam. Nenhum aspecto é bom ou ruim em si; é um tema a observar."},
    {"key": "numeros-mestres", "title": "Números mestres 11, 22 e 33 na numerologia",
     "brief": "Na numerologia pitagórica, a soma costuma ser reduzida a um dígito, mas 11, 22 e 33 são mantidos em alguns cálculos. Tradicionalmente, 11 simboliza intuição e inspiração, 22 a capacidade de construir em grande escala e 33 o serviço e o cuidado com o outro. Quem tem um número mestre também vive a energia do número reduzido (2, 4 e 6). Eles são vistos como convites a um desafio maior, não como privilégio. O CosmoAstral mostra o número mestre junto do reduzido."},
    {"key": "elementos-e-modalidades", "title": "Elementos e modalidades: a base dos 12 signos",
     "brief": "Os 12 signos se organizam em 4 elementos e 3 modalidades. Fogo: Áries, Leão, Sagitário (impulso e entusiasmo). Terra: Touro, Virgem, Capricórnio (concretude e constância). Ar: Gêmeos, Libra, Aquário (ideias e trocas). Água: Câncer, Escorpião, Peixes (emoção e sensibilidade). Modalidades: cardinais (Áries, Câncer, Libra, Capricórnio) iniciam; fixos (Touro, Leão, Escorpião, Aquário) sustentam; mutáveis (Gêmeos, Virgem, Sagitário, Peixes) adaptam. Cada signo combina um elemento e uma modalidade, e o quadro do mapa mostra o equilíbrio entre eles."},
    {"key": "transitos", "title": "Trânsitos planetários: como acompanhar o céu em relação ao seu mapa",
     "brief": "Trânsito é a posição atual de um planeta comparada à do seu mapa natal. Quando um planeta em trânsito forma um aspecto com um ponto do mapa, a astrologia lê um tema ativado naquele período. Planetas rápidos (Lua, Sol, Mercúrio, Vênus, Marte) criam temas curtos, de horas a poucas semanas; planetas lentos (Júpiter, Saturno, Urano, Netuno, Plutão) marcam fases de meses ou anos. Júpiter leva cerca de 12 anos para dar a volta no zodíaco e Saturno cerca de 29 anos e meio. É uma ferramenta de reflexão e planejamento, não de previsão."},
]


def next_topic(used_keys: set) -> Optional[Dict[str, str]]:
    return next((t for t in TOPICS if f"tema-{t['key']}" not in used_keys), None)


def week_key(now: datetime) -> str:
    iso = now.isocalendar()
    return f"ceu-{iso[0]}-w{iso[1]:02d}"


GLOSSARY = """Significados tradicionais (leitura simbólica, use só estes):
Sol: identidade e vitalidade. Lua: emoções e necessidades. Mercúrio: comunicação e raciocínio. Vênus: afeto, valores e gosto. Marte: ação e disposição. Júpiter: expansão e otimismo. Saturno: estrutura, limites e responsabilidade. Urano: mudança e originalidade. Netuno: imaginação e sensibilidade. Plutão: transformação profunda.
Aspectos: conjunção une as energias; sextil favorece cooperação; quadratura traz atrito que pede ação; trígono traz fluidez; oposição pede equilíbrio entre polos.
Fases da Lua: Nova simboliza começos; Quarto Crescente, ação; Cheia, culminância; Quarto Minguante, revisão e soltar.
Retrogradação é um efeito de perspectiva; na astrologia simbólica pede revisar e reorganizar, sem prever fatos."""


def sky_week_material(now: datetime) -> str:
    """Roteiro do «Céu da semana»: tudo calculado pela Swiss Ephemeris, nada vem da IA."""
    from app.services.moon_calendar import moon_calendar
    from app.services.public_sky import sky_today

    start = now.replace(hour=12, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=7)
    cal = moon_calendar(start, days=8)
    lines = [f"Semana de {start:%d/%m/%Y} a {end:%d/%m/%Y} (horário de Brasília)."]
    today = sky_today(start)
    lines.append("Posições no início da semana: " + "; ".join(
        f"{p['planet']} em {p['sign']} {p['degree']}°{' (retrógrado)' if p.get('retrograde') else ''}" for p in today["positions"]))
    lines.append(f"Mercúrio retrógrado no início da semana: {'sim' if today.get('mercury_retrograde') else 'não'}.")
    if today.get("aspects"):
        lines.append("Aspectos exatos no início da semana: " + "; ".join(
            f"{a['a']} {a['aspect']} {a['b']} (orbe {a['orb']}°)" for a in today["aspects"][:8]))
    for ph in cal["phases"]:
        lines.append(f"Fase da Lua: {ph['phase']} em {ph['moon_sign']} em {ph['at'][:16].replace('T', ' ')}.")
    for ps in cal["passages"]:
        if ps.get("enter"):
            lines.append(f"A Lua entra em {ps['sign']} em {ps['enter'][:16].replace('T', ' ')}.")
    lines.append(f"Número do dia universal no início da semana: {today.get('universal_day')}.")
    lines.append(GLOSSARY)
    return "\n".join(lines)
