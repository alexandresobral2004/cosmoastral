/** Textos próprios das páginas da Lua (escritos para este projeto, sem copiar de terceiros). */

export interface MoonSign {
  slug: string; // sem acento, usado na URL: lua-em-<slug>
  name: string;
  element: string;
  ruler: string;
  lead: string;
  feelings: string;
  daily: string[];
  care: string;
}

export const MOON_SIGNS: MoonSign[] = [
  { slug: 'aries', name: 'Áries', element: 'fogo', ruler: 'Marte',
    lead: 'Com a Lua em Áries, as emoções ficam rápidas e diretas: o que se sente pede ação imediata.',
    feelings: 'Há mais coragem, disposição e vontade de resolver, mas também impaciência e reações de pavio curto.',
    daily: ['Bom para começar tarefas paradas e fazer exercício físico.', 'Favorece decisões rápidas sobre assuntos simples.', 'Use a energia extra em algo concreto, sem esperar o ânimo vir depois.'],
    care: 'Respire antes de responder em uma discussão; o impulso do dia passa mais rápido do que parece.' },
  { slug: 'touro', name: 'Touro', element: 'terra', ruler: 'Vênus',
    lead: 'Com a Lua em Touro, o dia pede estabilidade, conforto e coisas que dão segurança.',
    feelings: 'O ritmo é mais lento e sensorial: comida, descanso, contato com a natureza e carinho ajudam a se sentir bem.',
    daily: ['Bom para cuidar do corpo, cozinhar e organizar as contas.', 'Favorece o que é concreto e duradouro.', 'Reserve tempo para pausas sem pressa.'],
    care: 'A teimosia aumenta: tente ceder em um ponto pequeno em vez de manter a posição só por hábito.' },
  { slug: 'gemeos', name: 'Gêmeos', element: 'ar', ruler: 'Mercúrio',
    lead: 'Com a Lua em Gêmeos, a mente fica ágil e a vontade é de falar, aprender e circular.',
    feelings: 'As emoções passam pela conversa: pôr em palavras o que se sente alivia, e a curiosidade fala mais alto.',
    daily: ['Bom para mensagens, reuniões rápidas, estudo e leitura.', 'Favorece resolver várias pendências pequenas.', 'Anote as ideias do dia; elas vêm em grande quantidade.'],
    care: 'A atenção dispersa: escolha duas prioridades e deixe o resto para depois.' },
  { slug: 'cancer', name: 'Câncer', element: 'água', ruler: 'Lua',
    lead: 'Com a Lua em Câncer, a Lua está em casa: o dia fica sensível, protetor e voltado ao lar e aos vínculos.',
    feelings: 'As emoções ficam mais intensas e a memória afetiva aparece; é natural buscar acolhimento e proximidade.',
    daily: ['Bom para cuidar da casa, da família e de quem você ama.', 'Favorece conversas afetuosas e refeições em companhia.', 'Respeite a necessidade de se recolher quando ela surgir.'],
    care: 'Cuidado para não levar tudo para o lado pessoal; um comentário solto pode pesar mais do que o sentido real.' },
  { slug: 'leao', name: 'Leão', element: 'fogo', ruler: 'Sol',
    lead: 'Com a Lua em Leão, o dia pede expressão, generosidade e vontade de ser visto e reconhecido.',
    feelings: 'O coração fica caloroso e criativo, com desejo de brilhar, celebrar e receber atenção.',
    daily: ['Bom para criar, apresentar ideias e liderar com entusiasmo.', 'Favorece gestos generosos e momentos de lazer.', 'Dê espaço ao lado lúdico, sem se cobrar tanto.'],
    care: 'O orgulho fica sensível: reconheça o esforço dos outros também, e peça elogio de forma direta se precisar.' },
  { slug: 'virgem', name: 'Virgem', element: 'terra', ruler: 'Mercúrio',
    lead: 'Com a Lua em Virgem, o dia favorece ordem, método e atenção aos detalhes.',
    feelings: 'A emoção se acalma quando as coisas estão em seu lugar; ser útil e resolver problemas dá sensação de paz.',
    daily: ['Bom para organizar a rotina, a saúde e os documentos.', 'Favorece revisar planos e corrigir pequenas falhas.', 'Faça listas curtas e risque o que foi feito.'],
    care: 'A autocrítica aumenta: não transforme os detalhes em motivo para se cobrar além da conta.' },
  { slug: 'libra', name: 'Libra', element: 'ar', ruler: 'Vênus',
    lead: 'Com a Lua em Libra, o dia se volta para as relações, a harmonia e o equilíbrio.',
    feelings: 'Há desejo de companhia, de beleza e de evitar atritos; o clima ao redor afeta o humor.',
    daily: ['Bom para parcerias, negociações gentis e decisões conjuntas.', 'Favorece cuidar da aparência e do ambiente.', 'Ouça os dois lados antes de se posicionar.'],
    care: 'A indecisão cresce: defina um prazo para decidir em vez de esperar que tudo fique perfeito.' },
  { slug: 'escorpiao', name: 'Escorpião', element: 'água', ruler: 'Marte (e Plutão, na astrologia moderna)',
    lead: 'Com a Lua em Escorpião, as emoções ficam profundas e o dia pede honestidade consigo mesmo.',
    feelings: 'Sentimentos intensos, desejo de ir ao fundo das questões e de viver vínculos de verdade, sem superficialidade.',
    daily: ['Bom para pesquisa, terapia, reflexão e assuntos reservados.', 'Favorece encerrar o que já não faz sentido.', 'Escreva o que sente antes de conversar sobre isso.'],
    care: 'Ciúme e desconfiança podem aparecer; confirme os fatos antes de tirar conclusões.' },
  { slug: 'sagitario', name: 'Sagitário', element: 'fogo', ruler: 'Júpiter',
    lead: 'Com a Lua em Sagitário, o humor sobe e a vontade é de ampliar horizontes, aprender e se movimentar.',
    feelings: 'Otimismo, senso de liberdade e vontade de ver o quadro maior; a rotina apertada incomoda.',
    daily: ['Bom para estudar, planejar viagens e conversar sobre ideias grandes.', 'Favorece atividades ao ar livre.', 'Procure um objetivo que dê sentido ao dia.'],
    care: 'Cuidado com promessas largas e exageros; combine só o que consegue cumprir.' },
  { slug: 'capricornio', name: 'Capricórnio', element: 'terra', ruler: 'Saturno',
    lead: 'Com a Lua em Capricórnio, o dia é de foco, disciplina e olhar para metas de longo prazo.',
    feelings: 'As emoções ficam mais contidas; há senso de dever e vontade de construir algo sólido.',
    daily: ['Bom para trabalho concentrado, planejamento e assuntos profissionais.', 'Favorece conversas sérias e decisões de médio prazo.', 'Divida metas grandes em passos pequenos.'],
    care: 'Não deixe a seriedade excluir o descanso; reserve um momento para se permitir sentir e se divertir.' },
  { slug: 'aquario', name: 'Aquário', element: 'ar', ruler: 'Saturno (e Urano, na astrologia moderna)',
    lead: 'Com a Lua em Aquário, o dia valoriza a independência, as ideias novas e o convívio entre amigos.',
    feelings: 'Há um certo distanciamento emocional e curiosidade pelo diferente; pensar ajuda a lidar com o que se sente.',
    daily: ['Bom para trabalhar em grupo, tecnologia e projetos coletivos.', 'Favorece soluções fora do comum.', 'Procure pessoas com quem você possa ser você mesmo.'],
    care: 'Cuidado para não se afastar de quem precisa de uma palavra afetuosa; mostre o que sente, mesmo que seja pouco.' },
  { slug: 'peixes', name: 'Peixes', element: 'água', ruler: 'Júpiter (e Netuno, na astrologia moderna)',
    lead: 'Com a Lua em Peixes, o dia é de sensibilidade, intuição e imaginação.',
    feelings: 'Absorve-se o clima dos outros com facilidade; a empatia é grande e o cansaço emocional também.',
    daily: ['Bom para criar, meditar, ouvir música e descansar.', 'Favorece gestos de compaixão e escuta.', 'Reserve momentos de silêncio para recarregar.'],
    care: 'Decisões práticas podem ficar nebulosas: deixe contratos e números importantes para outro dia, se puder.' },
];

export const signBySlug = (slug: string) => MOON_SIGNS.find((s) => `lua-em-${s.slug}` === slug);

export const PHASE_GUIDE: Array<{ nome: string; texto: string }> = [
  { nome: 'Lua Nova', texto: 'O céu está sem Lua visível. É o momento de recomeçar: definir intenções e plantar o que você quer ver crescer, sem pressa por resultados.' },
  { nome: 'Lua Crescente', texto: 'A luz aumenta a cada noite. Fase de construção e de dar continuidade ao que foi começado.' },
  { nome: 'Quarto Crescente', texto: 'Metade da Lua iluminada. Pede decisão, ação e ajustes diante dos primeiros obstáculos.' },
  { nome: 'Lua Cheia', texto: 'A Lua está totalmente iluminada. O que vinha sendo construído aparece com clareza; as emoções costumam ficar mais fortes.' },
  { nome: 'Lua Minguante', texto: 'A luz diminui. Fase de revisar, soltar o que pesa e descansar antes de um novo ciclo.' },
];

export const LUA_FAQ: Array<{ q: string; a: string }> = [
  { q: 'Como saber em que signo a Lua está hoje?', a: 'A Lua passa por um signo a cada dois dias e meio, aproximadamente. A tabela de passagens desta página mostra, em horário de Brasília, quando ela entra e sai de cada signo.' },
  { q: 'A Lua em cada signo muda o meu humor?', a: 'Na astrologia, a Lua representa as emoções e as necessidades do dia, e o signo dá o estilo dessas emoções. Não há comprovação científica de efeito sobre o humor; use como convite à reflexão.' },
  { q: 'Qual a diferença entre o signo da Lua hoje e a minha Lua natal?', a: 'A Lua de hoje vale para todos. A sua Lua natal é a posição da Lua no momento do seu nascimento, e dá o seu estilo emocional permanente.' },
];
