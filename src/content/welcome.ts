/** Textos da tela de boas-vindas (pt e en), separados da interface para facilitar a revisão. */

export type WelcomeLang = 'pt' | 'en';
export type WelcomeIcon = 'Compass' | 'Hash' | 'RefreshCw' | 'TrendingUp';

export interface WelcomeMap {
  icon: WelcomeIcon;
  title: string;
  what: string;
  use: string;
}

export interface WelcomeSituation {
  situation: string;
  tip: string;
  where: string;
}

export interface WelcomeContent {
  stepLabel: (current: number, total: number) => string;
  buttons: { back: string; next: string; skip: string; close: string; plans: string; start: string };
  intro: { title: string; lead: string; points: string[]; note: string };
  maps: { title: string; lead: string; items: WelcomeMap[] };
  daily: { title: string; lead: string; situations: WelcomeSituation[] };
  tips: { title: string; lead: string; items: string[] };
  next: { title: string; lead: string; withAccess: string; withoutAccess: string };
}

const pt: WelcomeContent = {
  stepLabel: (current, total) => `Passo ${current} de ${total}`,
  buttons: { back: 'Voltar', next: 'Próximo', skip: 'Pular', close: 'Fechar', plans: 'Ver os planos', start: 'Começar' },
  intro: {
    title: 'Bem-vindo ao Cosmo Astral',
    lead: 'Um espelho para você se conhecer melhor e planejar seus dias com mais calma.',
    points: [
      'Entenda seu jeito de sentir, decidir e se relacionar.',
      'Veja os melhores momentos para agir, esperar ou conversar.',
      'Receba todo dia uma orientação curta, pensada para o seu mapa.',
    ],
    note: 'Astrologia e numerologia são ferramentas de autoconhecimento. Elas ajudam você a pensar, não preveem o futuro nem decidem por você.',
  },
  maps: {
    title: 'O que você vai encontrar',
    lead: 'Quatro leituras que se complementam.',
    items: [
      {
        icon: 'Compass',
        title: 'Mapa astral',
        what: 'A foto do céu no momento em que você nasceu: Sol, Lua, Ascendente, planetas, casas e aspectos.',
        use: 'Serve para entender seu jeito de agir, sentir e se relacionar, e onde estão seus pontos fortes e seus desafios.',
      },
      {
        icon: 'Hash',
        title: 'Mapa numerológico',
        what: 'Números tirados do seu nome e da sua data de nascimento, como Caminho de Vida e Expressão.',
        use: 'Serve para ver tendências, talentos, desafios e o ciclo do seu ano pessoal.',
      },
      {
        icon: 'RefreshCw',
        title: 'Revolução solar',
        what: 'O mapa do momento do seu aniversário, que vale até o próximo.',
        use: 'Serve para ver os temas do seu ano: o que pede atenção, o que tende a se abrir e onde investir energia.',
      },
      {
        icon: 'TrendingUp',
        title: 'Trânsitos astrológicos',
        what: 'Onde os planetas estão hoje em relação ao seu mapa.',
        use: 'Serve para escolher o momento: quando agir, quando esperar e quando ter aquela conversa.',
      },
    ],
  },
  daily: {
    title: 'No seu dia a dia',
    lead: 'Use o sistema como apoio para pensar, nunca como ordem.',
    situations: [
      {
        situation: 'Vai tomar uma decisão de trabalho',
        tip: 'Veja o seu mapa e os trânsitos do período antes de se comprometer. Se o momento pede cautela, dê um tempo para decidir.',
        where: 'Mapa astral e Trânsitos',
      },
      {
        situation: 'Precisa de uma conversa difícil',
        tip: 'Confira a fase da Lua e se Mercúrio está retrógrado. Escolha um dia mais favorável para ouvir e ser ouvido.',
        where: 'Início e Texto do dia',
      },
      {
        situation: 'Quer começar um projeto novo',
        tip: 'Olhe o seu ano pessoal e a revolução solar para ver o tema do ano. Comece pequeno e acompanhe os sinais.',
        where: 'Mapa numerológico e Revolução solar',
      },
      {
        situation: 'Está cansado ou sobrecarregado',
        tip: 'Veja os biorritmos e o texto do dia. Reduza o que dá para adiar e proteja um tempo de descanso.',
        where: 'Biorritmos e Texto do dia',
      },
    ],
  },
  tips: {
    title: 'Dicas para começar',
    lead: 'Cinco hábitos simples para tirar proveito do sistema.',
    items: [
      'Leia o texto do dia pela manhã. Leva menos de um minuto.',
      'Antes de assinar, combinar ou decidir algo importante, confira a Lua e Mercúrio.',
      'Anote o que se confirmou no seu dia. Com o tempo, você aprende o seu padrão.',
      'Trate cada interpretação como uma pergunta para pensar, não como uma ordem.',
      'Em saúde, dinheiro e relacionamentos, use o sistema como apoio e procure profissionais quando precisar.',
    ],
  },
  next: {
    title: 'Pronto para começar',
    lead: 'Você pode rever este guia quando quiser, no menu "Como usar".',
    withAccess: 'Vá para o seu painel e comece pelo mapa astral.',
    withoutAccess: 'Para usar o sistema, escolha um plano. Cada plano mostra o que inclui e quantas interpretações por mês você tem.',
  },
};

const en: WelcomeContent = {
  stepLabel: (current, total) => `Step ${current} of ${total}`,
  buttons: { back: 'Back', next: 'Next', skip: 'Skip', close: 'Close', plans: 'See the plans', start: 'Get started' },
  intro: {
    title: 'Welcome to Cosmo Astral',
    lead: 'A mirror to know yourself better and plan your days with more calm.',
    points: [
      'Understand how you feel, decide and relate to others.',
      'See the best moments to act, wait or talk.',
      'Get a short daily guidance made for your chart.',
    ],
    note: 'Astrology and numerology are self-knowledge tools. They help you think; they do not predict the future or decide for you.',
  },
  maps: {
    title: 'What you will find',
    lead: 'Four readings that complement each other.',
    items: [
      {
        icon: 'Compass',
        title: 'Birth chart',
        what: 'A snapshot of the sky at the moment you were born: Sun, Moon, Ascendant, planets, houses and aspects.',
        use: 'Helps you understand how you act, feel and relate to others, and where your strengths and challenges are.',
      },
      {
        icon: 'Hash',
        title: 'Numerology map',
        what: 'Numbers drawn from your name and birth date, such as Life Path and Expression.',
        use: 'Helps you see trends, talents, challenges and the cycle of your personal year.',
      },
      {
        icon: 'RefreshCw',
        title: 'Solar return',
        what: 'The chart of the moment of your birthday, valid until the next one.',
        use: 'Helps you see the themes of your year: what needs attention, what tends to open up and where to invest energy.',
      },
      {
        icon: 'TrendingUp',
        title: 'Astrological transits',
        what: 'Where the planets are today in relation to your chart.',
        use: 'Helps you choose the moment: when to act, when to wait and when to have that conversation.',
      },
    ],
  },
  daily: {
    title: 'In your daily life',
    lead: 'Use the system as support for your thinking, never as an order.',
    situations: [
      {
        situation: 'About to make a work decision',
        tip: 'Check your chart and the transits of the period before committing. If the moment calls for caution, take time to decide.',
        where: 'Birth chart and Transits',
      },
      {
        situation: 'Need a difficult conversation',
        tip: 'Check the Moon phase and whether Mercury is retrograde. Pick a more favorable day to listen and be heard.',
        where: 'Home and Daily text',
      },
      {
        situation: 'Want to start a new project',
        tip: 'Look at your personal year and solar return to see the theme of the year. Start small and watch the signs.',
        where: 'Numerology map and Solar return',
      },
      {
        situation: 'Tired or overloaded',
        tip: 'Check your biorhythms and the daily text. Cut what you can postpone and protect some rest time.',
        where: 'Biorhythms and Daily text',
      },
    ],
  },
  tips: {
    title: 'Tips to get started',
    lead: 'Five simple habits to get the most out of the system.',
    items: [
      'Read the daily text in the morning. It takes less than a minute.',
      'Before signing, agreeing or deciding something important, check the Moon and Mercury.',
      'Note what actually happened in your day. Over time you learn your own pattern.',
      'Treat each interpretation as a question to think about, not as an order.',
      'For health, money and relationships, use the system as support and seek professionals when you need to.',
    ],
  },
  next: {
    title: 'Ready to start',
    lead: 'You can review this guide any time, in the "How to use" menu.',
    withAccess: 'Go to your dashboard and start with the birth chart.',
    withoutAccess: 'To use the system, choose a plan. Each plan shows what it includes and how many interpretations you get per month.',
  },
};

export const WELCOME: Record<WelcomeLang, WelcomeContent> = { pt, en };
