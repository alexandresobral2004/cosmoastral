/** Textos próprios da página «Céu de hoje» (escritos para este projeto, sem copiar de terceiros). */

export const PLANET_ROLE: Record<string, string> = {
  Sol: 'identidade e vitalidade',
  Lua: 'emoções e necessidades do dia',
  Mercúrio: 'pensamento e comunicação',
  Vênus: 'afeto, valores e prazer',
  Marte: 'ação e disposição',
  Júpiter: 'expansão e oportunidades',
  Saturno: 'responsabilidade e limites',
  Urano: 'mudanças e imprevistos',
  Netuno: 'intuição e imaginação',
  Plutão: 'transformações profundas',
};

export const ASPECT_MEANING: Record<string, { nome: string; texto: string }> = {
  conjunção: { nome: 'Conjunção', texto: 'as duas energias se somam e agem juntas, com força concentrada.' },
  sextil: { nome: 'Sextil', texto: 'há uma oportunidade que pede iniciativa para ser aproveitada.' },
  quadratura: { nome: 'Quadratura', texto: 'há atrito que pede ajuste e esforço, e costuma mover as coisas.' },
  trígono: { nome: 'Trígono', texto: 'a energia flui com facilidade e favorece o que já está em andamento.' },
  oposição: { nome: 'Oposição', texto: 'duas necessidades puxam em direções contrárias e pedem equilíbrio.' },
};

export const MOON_SIGN: Record<string, string> = {
  Áries: 'dia de impulso e iniciativa; cuidado com a impaciência.',
  Touro: 'dia de calma, corpo e conforto; bom para o que é concreto.',
  Gêmeos: 'dia de conversa, curiosidade e movimento de ideias.',
  Câncer: 'dia de sensibilidade, casa e vínculos de afeto.',
  Leão: 'dia de expressão, criatividade e vontade de brilhar.',
  Virgem: 'dia de organização, detalhes e cuidado com a rotina.',
  Libra: 'dia de equilíbrio, parcerias e busca de harmonia.',
  Escorpião: 'dia de intensidade emocional e assuntos profundos.',
  Sagitário: 'dia de otimismo, estudo e vontade de ampliar horizontes.',
  Capricórnio: 'dia de foco, disciplina e metas de longo prazo.',
  Aquário: 'dia de ideias novas, amizades e independência.',
  Peixes: 'dia de intuição, descanso e sensibilidade.',
};

export const UNIVERSAL_DAY: Record<number, string> = {
  1: 'Início e iniciativa: bom para dar o primeiro passo.',
  2: 'Cooperação: bom para ouvir, conciliar e trabalhar em dupla.',
  3: 'Expressão: bom para comunicar, criar e conviver.',
  4: 'Estrutura: bom para organizar, planejar e cumprir prazos.',
  5: 'Movimento: bom para mudar, aprender e negociar.',
  6: 'Cuidado: bom para família, casa e compromissos afetivos.',
  7: 'Recolhimento: bom para estudar, refletir e descansar.',
  8: 'Realização: bom para negócios, metas e decisões práticas.',
  9: 'Encerramento: bom para concluir, soltar e finalizar pendências.',
  11: 'Intuição elevada: bom para inspirar-se, com cuidado com o nervosismo.',
  22: 'Construção: bom para projetos grandes que pedem visão prática.',
  33: 'Serviço: bom para cuidar de outras pessoas sem se esquecer de si.',
};

export const MOON_PHASE: Record<string, string> = {
  'Lua Nova': 'momento de recomeço: plante intenções, sem pressa de ver resultado.',
  'Lua Crescente': 'energia de construção: dê continuidade ao que começou.',
  'Quarto Crescente': 'momento de decisão: ações e ajustes pedem coragem.',
  'Lua Crescente Gibosa': 'fase de refinamento: acerte os detalhes antes da Lua Cheia.',
  'Lua Cheia': 'ponto alto: o que vinha sendo construído aparece com clareza.',
  'Lua Minguante Gibosa': 'fase de partilha e gratidão: compartilhe o que aprendeu.',
  'Quarto Minguante': 'momento de revisão: corte excessos e ajuste a rota.',
  'Lua Minguante': 'fase de encerramento: descanse e solte o que pesa.',
};

export const FAQ: Array<{ q: string; a: string }> = [
  {
    q: 'O que é o céu de hoje?',
    a: 'É a posição real do Sol, da Lua e dos planetas no zodíaco no dia de hoje, calculada com efemérides astronômicas, e os ângulos (aspectos) que eles formam entre si.',
  },
  {
    q: 'O que é Lua fora de curso?',
    a: 'É o período em que a Lua não forma mais aspectos com os planetas antes de entrar no próximo signo. Na tradição astrológica, é um momento para rotina e descanso, e não para começar algo importante.',
  },
  {
    q: 'O que é o número do dia?',
    a: 'Na numerologia, é a soma reduzida do dia, do mês e do ano da data de hoje. Descreve o tom coletivo do dia. O seu dia pessoal depende da sua data de nascimento.',
  },
  {
    q: 'Como saber o que isso significa para mim?',
    a: 'O céu de hoje é igual para todos, mas o efeito varia conforme o seu mapa astral. Crie o seu mapa grátis para ver a orientação do dia feita para você.',
  },
];
