// Conteúdo da landing sobre o sistema. Só descreve o que o produto entrega hoje (ver backend/app/services/plans.py).

export const COMO_FUNCIONA = [
  { passo: '1', titulo: 'Informe seus dados', texto: 'Data, hora e local de nascimento. Sem a hora exata, o mapa ainda sai, com menos detalhes.' },
  { passo: '2', titulo: 'Receba sua leitura', texto: 'O significado do seu mapa e dos seus números, em linguagem simples.' },
  { passo: '3', titulo: 'Aprofunde quando quiser', texto: 'Texto do dia, ciclos, relações e chat, nos planos pagos.' },
];

// Exemplo fictício: não é um mapa real de ninguém. Deve ser rotulado como ilustrativo na tela.
export const EXEMPLO_FICTICIO = {
  nome: 'Pessoa fictícia',
  nascimento: '15/03/1990',
  mapa: [
    { label: 'Sol', valor: 'Peixes' },
    { label: 'Lua', valor: 'Câncer' },
    { label: 'Ascendente', valor: 'Escorpião' },
  ],
  numerologia: [
    { label: 'Número de vida', valor: '7' },
    { label: 'Número da expressão', valor: '3' },
  ],
};

export const RECURSOS_DO_SISTEMA = [
  { titulo: 'Mapa astral', texto: 'O significado dos seus planetas, signos e casas, explicado sem jargão.' },
  { titulo: 'Numerologia', texto: 'Número de vida, expressão e outros números do seu nome e da sua data.' },
  { titulo: 'Texto do dia', texto: 'A energia do dia para o seu signo e o seu número, no seu e-mail. Plano Essencial.' },
  { titulo: 'Ciclos e relações', texto: 'Revolução solar e sinastria, para planejar o ano e entender relações. Plano Completo.' },
  { titulo: 'Chat com o seu mapa', texto: 'Perguntas livres, com respostas baseadas no seu mapa. Plano Mestre.' },
  { titulo: 'Guia de astrologia', texto: 'Signos, casas e planetas para aprender com calma, sem pressa.' },
];
