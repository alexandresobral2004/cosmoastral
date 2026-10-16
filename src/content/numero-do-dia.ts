/** Textos próprios das páginas de numerologia (escritos para este projeto, sem copiar de terceiros). */

export interface NumberMeaning {
  tema: string;
  favorece: string;
  cautela: string;
}

export const PERSONAL_NUMBER: Record<number, NumberMeaning> = {
  1: { tema: 'Iniciativa', favorece: 'começar, decidir e tomar a frente de um assunto.', cautela: 'impaciência e vontade de impor o próprio ritmo.' },
  2: { tema: 'Cooperação', favorece: 'ouvir, conciliar, trabalhar em dupla e cuidar dos vínculos.', cautela: 'indecisão e sensibilidade em excesso.' },
  3: { tema: 'Expressão', favorece: 'comunicar, criar, conviver e mostrar suas ideias.', cautela: 'dispersão e gastos por impulso.' },
  4: { tema: 'Estrutura', favorece: 'organizar, planejar, cumprir prazos e cuidar das finanças práticas.', cautela: 'rigidez e excesso de carga.' },
  5: { tema: 'Movimento', favorece: 'mudar, aprender, viajar e negociar.', cautela: 'inconstância e excessos.' },
  6: { tema: 'Cuidado', favorece: 'família, casa, compromissos afetivos e harmonia.', cautela: 'assumir responsabilidades demais.' },
  7: { tema: 'Recolhimento', favorece: 'estudar, analisar, refletir e descansar.', cautela: 'isolamento e decidir sem informação.' },
  8: { tema: 'Realização', favorece: 'negócios, metas, autoridade e decisões práticas.', cautela: 'controle excessivo e trabalho sem pausa.' },
  9: { tema: 'Encerramento', favorece: 'concluir, perdoar, doar e finalizar pendências.', cautela: 'recomeçar cedo demais antes de fechar o ciclo.' },
  11: { tema: 'Intuição elevada', favorece: 'inspirar-se, orientar outras pessoas e ouvir a intuição.', cautela: 'ansiedade e nervosismo.' },
  22: { tema: 'Construção', favorece: 'projetos grandes que pedem visão e prática.', cautela: 'pressão por perfeição.' },
  33: { tema: 'Serviço', favorece: 'cuidar de outras pessoas e de causas coletivas.', cautela: 'esquecer de si mesmo.' },
};

export const PERIOD_HELP = {
  year: 'O ano pessoal dá o clima do ano inteiro, de 1º de janeiro a 31 de dezembro.',
  month: 'O mês pessoal mostra o capítulo do mês dentro do seu ano.',
  day: 'O dia pessoal dá o tom do dia dentro do seu mês.',
};

export const NUMERO_FAQ: Array<{ q: string; a: string }> = [
  {
    q: 'Como calcular o dia pessoal?',
    a: 'Some os dígitos do dia, do mês e do ano pessoal para chegar ao mês pessoal, e some o dia de hoje a ele. O ano pessoal vem do dia e do mês do seu nascimento mais o ano atual. Reduza cada soma até um dígito (os números 11, 22 e 33 são mantidos como mestres). A calculadora desta página faz tudo isso.',
  },
  {
    q: 'Qual a diferença entre o número do dia e o dia pessoal?',
    a: 'O número do dia vem apenas da data de hoje e vale para todos. O dia pessoal soma a sua data de nascimento e por isso muda de pessoa para pessoa.',
  },
  {
    q: 'O ano pessoal começa em janeiro ou no aniversário?',
    a: 'Aqui usamos o ano civil: o ano pessoal vira em 1º de janeiro. Algumas escolas de numerologia viram no aniversário, e por isso o resultado pode diferir entre sites.',
  },
  {
    q: 'A numerologia prevê o futuro?',
    a: 'Não há evidência científica de que os números prevejam acontecimentos. Usamos a numerologia como uma ferramenta de reflexão e planejamento, para pensar no tom do dia e nas escolhas.',
  },
  {
    q: 'Meus dados de nascimento ficam salvos?',
    a: 'Não. A calculadora desta página faz a conta no seu navegador e não envia a data para lugar nenhum.',
  },
];
