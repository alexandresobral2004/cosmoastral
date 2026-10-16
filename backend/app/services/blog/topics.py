"""Temas perenes (guias) e roteiro dos dados da semana. A IA só desenvolve o que está no roteiro."""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

# Cada roteiro traz só fatos de manual da tradição; a IA os explica, não acrescenta outros.
TOPICS: List[Dict[str, str]] = [
    {"key": "amor-venus-e-marte", "area": "amor", "title": "Vênus e Marte: como você ama e como lida com o desejo",
     "brief": "Na astrologia, Vênus simboliza afeto, valores e o jeito de dar e receber carinho; Marte simboliza desejo, iniciativa e a forma de lidar com conflitos. O signo de cada um no mapa colore o estilo. Elementos: em fogo, o afeto costuma ser expressivo e direto; em terra, concreto e constante (gestos, presença); em ar, feito de conversa e ideias; em água, emocional e profundo. A casa 5 fala de romance e prazer; a casa 7, de parcerias. Conhecer o próprio estilo ajuda a pedir o que precisa e a entender o estilo do outro. É leitura simbólica e não decide compatibilidade."},
    {"key": "familia-casa-4-e-lua", "area": "familia", "title": "Família e raízes no mapa astral: Lua e casa 4",
     "brief": "Na astrologia, a Lua simboliza acolhimento, hábitos emocionais e o que nos faz sentir seguros; a casa 4, ligada ao Fundo do Céu (IC), simboliza o lar, as raízes e a história familiar. Saturno, quando aparece nessas áreas, é associado a regras, limites e responsabilidade. Elementos no convívio: fogo precisa de movimento e reconhecimento; terra, de rotina e previsibilidade; ar, de conversa e espaço; água, de proximidade emocional. Conhecer essas necessidades ajuda a negociar a rotina da casa e a entender por que cada pessoa da família reage de um jeito. Leitura simbólica, sem diagnóstico de famílias."},
    {"key": "trabalho-meio-do-ceu", "area": "trabalho", "title": "Vida profissional no mapa astral: Meio do Céu e casa 10",
     "brief": "O Meio do Céu (MC) é o ponto mais alto do mapa e, na astrologia, simboliza vocação, imagem pública e a direção que a pessoa quer seguir na carreira; a casa 10 está ligada a ele. A casa 6 fala da rotina de trabalho e a casa 2, dos recursos e do valor que damos ao que fazemos. Mercúrio simboliza comunicação e raciocínio (reuniões, e-mails); Saturno, estrutura, disciplina e prazos; Júpiter, expansão e confiança. O mapa serve para refletir sobre talentos e ambientes que combinam com você. Não prevê promoção, salário nem resultados e não substitui orientação de carreira ou financeira."},
    {"key": "saude-lua-sono-e-rotina", "area": "saude", "title": "Bem-estar e astrologia: Lua, rotina e descanso",
     "brief": "Na astrologia, a Lua simboliza ritmos, emoções e necessidades do corpo e da mente; ela muda de signo a cada dois dias e meio e completa um ciclo de fases em cerca de 29,5 dias. A casa 6 fala de rotina e cuidado cotidiano. Algumas pessoas usam as fases como lembrete simbólico: Lua Nova para começar um hábito pequeno, Lua Cheia para perceber o cansaço e as emoções, Minguante para desacelerar e descansar. A Lua é dita sem curso (vazia) quando não faz aspecto com outro astro antes de mudar de signo, período que a tradição associa a pausas. Não há evidência científica de que a Lua cause problemas de saúde; use como convite à atenção e ao autocuidado, e procure um profissional de saúde diante de qualquer preocupação."},
    {"key": "amor-lua-e-necessidades", "area": "amor", "title": "O que a Lua conta sobre o que você precisa num relacionamento",
     "brief": "Na astrologia, a Lua simboliza as necessidades emocionais: como a pessoa se sente cuidada, o que a acalma e como reage quando se sente insegura. O signo lunar dá o estilo: Lua em signos de fogo tende a precisar de entusiasmo e reconhecimento; em terra, de segurança e gestos concretos; em ar, de conversa e leveza; em água, de proximidade e acolhimento. Duas pessoas com necessidades diferentes podem se entender quando falam do que precisam em vez de esperar que o outro adivinhe. É leitura simbólica e não mede a compatibilidade de um casal."},
    {"key": "trabalho-mercurio-e-comunicacao", "area": "trabalho", "title": "Mercúrio no trabalho: como você se comunica e decide",
     "brief": "Mercúrio simboliza comunicação, raciocínio e aprendizado, e o signo dele no mapa descreve o estilo. Fogo: fala direta e rápida; terra: objetiva e prática; ar: curiosa, gosta de trocar ideias; água: intuitiva e sensível ao clima da conversa. Mercúrio faz retrogradação três a quatro vezes por ano, por cerca de três semanas, e a leitura simbólica associa esses períodos a revisar e reler antes de enviar ou assinar algo. Dicas gerais compatíveis com a tradição: ouvir antes de responder, confirmar combinados por escrito e deixar um tempo para revisar. Não é orientação jurídica nem prevê falhas."},
    {"key": "familia-elementos-na-convivencia", "area": "familia", "title": "Convivência em casa: o que cada elemento precisa",
     "brief": "Os signos se agrupam em quatro elementos. Fogo (Áries, Leão, Sagitário): energia, entusiasmo e vontade de agir. Terra (Touro, Virgem, Capricórnio): praticidade, constância e cuidado concreto. Ar (Gêmeos, Libra, Aquário): conversa, ideias e independência. Água (Câncer, Escorpião, Peixes): sensibilidade, intuição e vínculo emocional. Na tradição, em casa, o fogo se expressa em atividade, a terra em organização, o ar em diálogo e a água em acolhimento. Quando os elementos são diferentes, ajuda combinar rotinas, dar espaço e dizer com clareza o que cada um precisa. É um símbolo para conversa, não um rótulo para pessoas."},
    {"key": "saude-saturno-limites-e-habitos", "area": "saude", "title": "Hábitos que cabem na sua vida: Saturno e a constância",
     "brief": "Na astrologia, Saturno simboliza estrutura, limites, disciplina e paciência; leva cerca de 29 anos e meio para dar a volta no zodíaco, e por volta dos 29 e dos 58 anos ocorre o chamado retorno de Saturno, lido como momento de revisar compromissos. A casa 6 fala de rotina e hábitos. A leitura simbólica sugere hábitos pequenos e regulares em vez de mudanças radicais: dormir um pouco mais cedo, fazer pausas, caminhar, organizar a semana. Cuidar do descanso e dos limites é visto como parte do cuidado consigo. Não é orientação médica nem trata de doenças; diante de qualquer sintoma ou preocupação, procure um profissional de saúde."},
    {"key": "amor-sinastria", "area": "amor", "title": "Compatibilidade em casal: o que a sinastria olha de verdade",
     "brief": "Sinastria é a comparação de dois mapas astrais. A tradição olha os aspectos entre os astros de cada pessoa, principalmente Lua (necessidades emocionais), Vênus (afeto), Marte (desejo e conflito) e Mercúrio (conversa). Aspectos de trígono e sextil indicam facilidade; quadratura e oposição indicam pontos que pedem diálogo. Nenhum aspecto decide se uma relação dá certo: o que conta é como as pessoas conversam, respeitam limites e cuidam do vínculo. A sinastria serve para entender o outro e a si mesmo, e não para prever o futuro de um casal. O CosmoAstral tem a ferramenta de sinastria."},
    {"key": "caminho-de-vida", "area": "geral", "title": "Número do Caminho de Vida",
     "brief": "Na numerologia pitagórica, o Caminho de Vida resulta da soma da data de nascimento (dia, mês e ano) reduzida a um dígito de 1 a 9, ou mantida nos números mestres 11, 22 e 33. Exemplo: 15/08/1990 soma 1+5+0+8+1+9+9+0 = 33, número mestre que se mostra junto do reduzido 6. Tradicionalmente: 1 liga-se à iniciativa e à independência; 2 à cooperação e sensibilidade; 3 à comunicação e criatividade; 4 à estrutura e disciplina; 5 à mudança e liberdade; 6 ao cuidado e à responsabilidade; 7 à análise e à introspecção; 8 à realização e ao trabalho com recursos; 9 à compaixão e ao encerramento de ciclos. É um símbolo para reflexão, não destino."},
    {"key": "ano-pessoal", "area": "geral", "title": "Ano Pessoal na numerologia",
     "brief": "O Ano Pessoal soma o dia e o mês de nascimento ao ano corrente e reduz a um dígito. Na numerologia, forma ciclos de 9 anos: o 1 abre um ciclo e o 9 o encerra. Em 1º de janeiro o número muda. Associações tradicionais: 1 começos; 2 parcerias e paciência; 3 expressão; 4 base e organização; 5 mudanças; 6 família e compromissos; 7 estudo e pausa; 8 conquistas materiais; 9 balanço e desapego. Serve como tema de reflexão do ano, sem previsão de fatos."},
    {"key": "lua-nova-e-cheia", "area": "saude", "title": "Lua Nova e Lua Cheia: como a astrologia lê cada fase",
     "brief": "O ciclo sinódico da Lua dura cerca de 29,5 dias e é medido pela distância angular entre Sol e Lua. Na Lua Nova a distância é zero grau (conjunção); no Quarto Crescente, 90 graus; na Lua Cheia, 180 graus (oposição); no Quarto Minguante, 270 graus. Na tradição astrológica, a Lua Nova simboliza começos e intenções; o crescente, ação e construção; a cheia, culminância e percepção; o minguante, revisão e soltar o que não serve. O calendário muda a cada ano e pode ser consultado no CosmoAstral."},
    {"key": "mercurio-retrogrado", "area": "trabalho", "title": "Mercúrio retrógrado: o que é e o que não é",
     "brief": "Retrogradação é um efeito de perspectiva: vista da Terra, um planeta parece andar para trás no céu por um tempo, porque a Terra o ultrapassa ou é ultrapassada em sua órbita. Mercúrio faz isso cerca de três a quatro vezes por ano, por aproximadamente três semanas cada vez. Na astrologia, Mercúrio simboliza comunicação, raciocínio e deslocamentos, e o período retrógrado é associado a revisar, reler e reorganizar. Não há evidência científica de que equipamentos falhem por causa disso; a leitura é simbólica e serve para planejar com mais cuidado."},
    {"key": "sol-lua-ascendente", "area": "geral", "title": "Sol, Lua e Ascendente: o trio principal do mapa astral",
     "brief": "O signo solar é o signo em que o Sol estava no nascimento e, na astrologia, simboliza a identidade e a vitalidade. O signo lunar indica a Lua no nascimento e simboliza emoções e necessidades; a Lua muda de signo a cada dois dias e meio, aproximadamente. O Ascendente é o signo que subia no horizonte leste no instante e no local do nascimento e simboliza a forma de se apresentar ao mundo; por depender da hora exata, muda em torno de 4 minutos de tempo a cada grau. Por isso a hora de nascimento importa para o mapa."},
    {"key": "casas-astrologicas", "area": "geral", "title": "As 12 casas do mapa astral",
     "brief": "As casas dividem o céu visto do local de nascimento em 12 setores que representam áreas da vida. Tradicionalmente: casa 1 identidade; 2 recursos; 3 comunicação; 4 lar e raízes; 5 criatividade e prazer; 6 rotina e saúde do cotidiano; 7 relações; 8 transformações e recursos compartilhados; 9 estudos e viagens; 10 carreira e vocação; 11 amizades e projetos coletivos; 12 recolhimento e inconsciente. Há vários sistemas de divisão; o CosmoAstral usa Placidus na roda do mapa. A leitura é simbólica."},
    {"key": "aspectos-astrologicos", "area": "geral", "title": "Aspectos astrológicos: conjunção, trígono, quadratura e oposição",
     "brief": "Aspectos são ângulos entre dois astros no mapa. Conjunção: 0 grau, astros que se fundem. Sextil: 60 graus, cooperação. Quadratura: 90 graus, atrito que pede ação. Trígono: 120 graus, fluidez. Oposição: 180 graus, polaridade que pede equilíbrio. A margem de tolerância se chama orbe; quanto menor, mais forte o aspecto. Aspecto é aplicativo quando os astros se aproximam do ângulo exato e separativo quando se afastam. Nenhum aspecto é bom ou ruim em si; é um tema a observar."},
    {"key": "numeros-mestres", "area": "geral", "title": "Números mestres 11, 22 e 33 na numerologia",
     "brief": "Na numerologia pitagórica, a soma costuma ser reduzida a um dígito, mas 11, 22 e 33 são mantidos em alguns cálculos. Tradicionalmente, 11 simboliza intuição e inspiração, 22 a capacidade de construir em grande escala e 33 o serviço e o cuidado com o outro. Quem tem um número mestre também vive a energia do número reduzido (2, 4 e 6). Eles são vistos como convites a um desafio maior, não como privilégio. O CosmoAstral mostra o número mestre junto do reduzido."},
    {"key": "elementos-e-modalidades", "area": "geral", "title": "Elementos e modalidades: a base dos 12 signos",
     "brief": "Os 12 signos se organizam em 4 elementos e 3 modalidades. Fogo: Áries, Leão, Sagitário (impulso e entusiasmo). Terra: Touro, Virgem, Capricórnio (concretude e constância). Ar: Gêmeos, Libra, Aquário (ideias e trocas). Água: Câncer, Escorpião, Peixes (emoção e sensibilidade). Modalidades: cardinais (Áries, Câncer, Libra, Capricórnio) iniciam; fixos (Touro, Leão, Escorpião, Aquário) sustentam; mutáveis (Gêmeos, Virgem, Sagitário, Peixes) adaptam. Cada signo combina um elemento e uma modalidade, e o quadro do mapa mostra o equilíbrio entre eles."},
    {"key": "transitos", "area": "geral", "title": "Trânsitos planetários: como acompanhar o céu em relação ao seu mapa",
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
Áreas da vida (tradição): amor e relacionamentos ligam-se a Vênus, Marte e à Lua; família, à Lua e à casa 4; vida profissional, a Mercúrio, Saturno, Júpiter e ao Meio do Céu; saúde e bem-estar, à Lua, à rotina (casa 6) e a Saturno (limites e descanso), sempre como autocuidado.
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
    lines.append("Organize o artigo pelas quatro áreas (amor, família, vida profissional, saúde e bem-estar) usando só os dados acima e o glossário; a seção final «Na prática» reúne 3 sugestões para a semana.")
    lines.append(GLOSSARY)
    return "\n".join(lines)
