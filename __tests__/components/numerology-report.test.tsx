import React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { NumerologyReportView } from '@/components/numerology-report';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getNumerologyReport: jest.fn(), getNumerologyStory: jest.fn(), generateNumerologyStory: jest.fn(), getKarmicDebts: jest.fn() },
}));

const fonte = { obra: 'Numerologia Pitagórica', autor: 'Roberto Machado (ABRAN)', paginas: 'pp. 34-35' };
const report = {
  nome: 'Ana Maria Lima',
  data_nascimento: '1990-03-05',
  idade: 36,
  metodo: 'Cálculo conforme o capítulo 3.',
  aviso: 'Os textos sintetizam a obra.',
  nota_metodo: {
    texto: 'Outras escolas usam outra tabela.',
    fonte: { obra: 'Numerologia Fácil', autor: 'Regina Maria Azevedo', paginas: 'pp. 14-18' },
  },
  fonte: { obra: 'x', autor: 'y', edicao: 'z', natureza: 'Síntese em palavras próprias.' },
  obras_extras: [{ obra: 'O Livro da Numerologia', autor: 'Joy Woodward' }],
  capa: {
    destaques: [
      { chave: 'caminho_do_destino', rotulo: 'Caminho do Destino', numero: 9, palavras: 'solicitude, compreensão' },
      { chave: 'motivacao', rotulo: 'Motivação', numero: 5, palavras: 'liberdade, mudanças' },
      { chave: 'eu_intimo', rotulo: 'Eu Íntimo', numero: 7, palavras: 'introspecção, autocontrole' },
      { chave: 'expressao', rotulo: 'Expressão', numero: 3, palavras: 'imaginação, criatividade' },
    ],
  },
  mapa: {
    ciclos: [
      { id: 'C1', numero: 3, inicio: 0, fim: 28 },
      { id: 'C2', numero: 5, inicio: 29, fim: 56 },
      { id: 'C3', numero: 1, inicio: 57, fim: null },
    ],
    realizacoes: [
      { id: 'R1', numero: 8, inicio: 0, fim: 27 },
      { id: 'R2', numero: 6, inicio: 28, fim: 37 },
      { id: 'R3', numero: 5, inicio: 38, fim: 47 },
      { id: 'R4', numero: 4, inicio: 48, fim: null },
    ],
    desafios: [],
  },
  secoes: [
    {
      id: 'presente',
      proposito: 'Mostra o que está em curso agora.',
      titulo: 'O que você vive agora (presente)',
      introducao: { texto: 'Texto de abertura da seção.', fonte },
      itens: [
        {
          rotulo: 'Ano Pessoal 9 – de 05/03/2026 a 05/03/2027',
          numero: 9,
          blocos: [
            { tipo: 'palavras', titulo: 'Palavras da Vibração 9', texto: 'solicitude, compreensão', fonte },
            { tipo: 'negativo', titulo: 'O que observar', texto: 'Texto de síntese.', fonte },
          ],
        },
      ],
    },
    {
      id: 'foco',
      titulo: 'Seu foco agora e os próximos passos',
      itens: [
        {
          rotulo: 'Para refletir',
          numero: null,
          blocos: [{ tipo: 'pergunta', titulo: 'Perguntas para você', texto: 'Primeira pergunta?\nSegunda pergunta?', fonte: null }],
        },
      ],
    },
  ],
};

beforeEach(() => {
  jest.clearAllMocks();
  (apiService.getNumerologyStory as jest.Mock).mockResolvedValue({ partes: [], completa: false });
  (apiService.getKarmicDebts as jest.Mock).mockResolvedValue({ conceito: null, dividas: [] });
});

const openReport = async () => {
  (apiService.getNumerologyReport as jest.Mock).mockResolvedValue(report);
  render(<NumerologyReportView />);
  await userEvent.click(screen.getByRole('button', { name: /gerar o meu mapa numerológico/i }));
  await waitFor(() => expect(screen.getByRole('heading', { level: 2, name: 'Ana Maria Lima' })).toBeInTheDocument());
};

describe('NumerologyReportView', () => {
  it('só busca o relatório quando a pessoa pede', async () => {
    (apiService.getNumerologyReport as jest.Mock).mockResolvedValue(report);
    render(<NumerologyReportView />);
    expect(apiService.getNumerologyReport).not.toHaveBeenCalled();
    expect(screen.getByRole('heading', { level: 1, name: /os números que regem a sua vida/i })).toBeInTheDocument();
  });

  it('mostra a capa com os quatro números principais e a data de nascimento', async () => {
    await openReport();
    const medallions = within(screen.getByRole('list', { name: /quatro números principais/i })).getAllByRole('listitem');
    expect(medallions).toHaveLength(4);
    expect(within(medallions[0]).getByText('Caminho do Destino')).toBeInTheDocument();
    expect(within(medallions[0]).getByText('solicitude, compreensão')).toBeInTheDocument();
    expect(screen.getByText(/Nascimento em 05\/03\/1990 · 36 anos/)).toBeInTheDocument();
  });

  it('tem navegação por seções com links para âncoras existentes', async () => {
    await openReport();
    const nav = screen.getByRole('navigation', { name: /seções do relatório/i });
    const links = within(nav).getAllByRole('link');
    expect(links.map(l => l.textContent)).toEqual(['Presente', 'Foco agora']);
    for (const link of links) {
      const id = link.getAttribute('href')!.slice(1);
      expect(document.getElementById(id)).not.toBeNull();
    }
  });

  it('desenha a linha do tempo marcando o ciclo atual', async () => {
    await openReport();
    const timeline = screen.getByRole('img', { name: /você está aos 36 anos, no ciclo C2/i });
    expect(timeline).toBeInTheDocument();
    expect(screen.getByText('Você, 36 anos')).toBeInTheDocument();
    expect(timeline.querySelector('.nr-tl-seg-current')).toHaveTextContent('C2');
  });

  it('mostra palavras como chips, cada trecho com a fonte', async () => {
    await openReport();
    const presente = screen.getByRole('region', { name: /o que você vive agora/i });
    const chip = within(presente).getByText('solicitude');
    expect(chip.closest('ul')).toHaveClass('nr-chips');
    expect(within(presente).getByText(/O que esta parte mostra:/).closest('p')).toHaveTextContent('Mostra o que está em curso agora.');
    // citação curta (Machado, pp. 34-35) só uma vez enquanto a fonte não muda no item
    const article = within(within(presente).getByRole('article'));
    expect(article.getAllByText('Machado, pp. 34-35')).toHaveLength(1);
  });

  it('lista também as obras citadas fora das seções e aponta o glossário', async () => {
    await openReport();
    expect(screen.getByText('Woodward')).toBeInTheDocument();
    expect(screen.getByText(/veja «como ler», no fim/i)).toBeInTheDocument();
  });

  it('mantém aviso, método e nota sobre a tabela pitagórica', async () => {
    await openReport();
    expect(screen.getByText('Os textos sintetizam a obra.')).toBeInTheDocument();
    expect(screen.getByText('Por que a tabela pitagórica')).toBeInTheDocument();
    expect(screen.getByText('Azevedo, pp. 14-18')).toBeInTheDocument();
    const refs = screen.getByRole('region', { name: /obras citadas/i });
    expect(within(refs).getByText('Machado')).toBeInTheDocument();
    expect(within(refs).getByText(/Numerologia Fácil/)).toBeInTheDocument();
  });

  it('mostra erro e permite tentar de novo', async () => {
    (apiService.getNumerologyReport as jest.Mock).mockRejectedValue(new Error('falha'));
    render(<NumerologyReportView />);
    await userEvent.click(screen.getByRole('button', { name: /gerar o meu mapa numerológico/i }));
    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(/não foi possível montar o relatório/i));
    expect(screen.getByRole('button', { name: /gerar o meu mapa numerológico/i })).toBeEnabled();
  });

  describe('história do mapa por IA', () => {
    const ausentes = ['retrato', 'passado', 'presente', 'fio'].map(id => ({ id, titulo: id, secao: 'destino', estado: 'ausente' }));
    const prontas = [
      { id: 'retrato', titulo: 'Quem você é', proposito: 'Mostra quem você é por dentro e por fora.', secao: 'destino', estado: 'pronta', texto: 'Você busca liberdade (Machado, p. 39).', descartados: 1 },
      { id: 'passado', titulo: 'O que você já viveu', secao: 'passado', estado: 'pronta', texto: 'Fase vivida (Machado, p. 57).', descartados: 0 },
    ];

    beforeEach(() => {
      (apiService.getNumerologyStory as jest.Mock).mockResolvedValue({ partes: ausentes, completa: false });
    });

    it('só gera a história quando a pessoa pede e mostra cada parte', async () => {
      (apiService.generateNumerologyStory as jest.Mock).mockResolvedValue({ partes: prontas, completa: true });
      await openReport();
      expect(apiService.generateNumerologyStory).not.toHaveBeenCalled();

      await userEvent.click(await screen.findByRole('button', { name: /escrever a história do meu mapa/i }));
      expect(await screen.findByRole('heading', { name: 'Quem você é' })).toBeInTheDocument();
      expect(screen.getByRole('heading', { name: 'O que você já viveu' })).toBeInTheDocument();
      expect(screen.getByText(/1 descartado\)/)).toBeInTheDocument();
      expect(screen.getByText('Mostra quem você é por dentro e por fora.')).toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /escrever a história|atualizar a história/i })).not.toBeInTheDocument();
    });

    it('mostra a história já salva sem gerar de novo e oferece atualizar o que ficou velho', async () => {
      (apiService.getNumerologyStory as jest.Mock).mockResolvedValue({
        partes: [{ ...prontas[0], estado: 'desatualizada' }, { ...ausentes[1] }],
        completa: false,
      });
      await openReport();
      expect(await screen.findByText(/Você busca liberdade/)).toBeInTheDocument();
      expect(screen.getByText(/desatualizada/i)).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /atualizar a história/i })).toBeEnabled();
      expect(apiService.generateNumerologyStory).not.toHaveBeenCalled();
    });

    it('avisa quando não consegue escrever e permite tentar de novo', async () => {
      (apiService.generateNumerologyStory as jest.Mock).mockRejectedValue(new Error('x'));
      await openReport();
      await userEvent.click(await screen.findByRole('button', { name: /escrever a história do meu mapa/i }));
      await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(/não foi possível escrever a história/i));
      expect(screen.getByRole('button', { name: /escrever a história do meu mapa/i })).toBeEnabled();
    });
  });
});
