import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { NumerologyReportView } from '@/components/numerology-report';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getNumerologyReport: jest.fn(), getNumerologyReportInterpretation: jest.fn() },
}));

const fonte = { obra: 'Numerologia Pitagórica', autor: 'Roberto Machado (ABRAN)', paginas: 'pp. 34-35' };
const report = {
  nome: 'Ana Maria Lima',
  data_nascimento: '1990-03-05',
  idade: 36,
  metodo: 'Cálculo conforme o capítulo 3.',
  aviso: 'Os textos sintetizam a obra.',
  nota_metodo: { texto: 'Outras escolas usam outra tabela.', fonte: { obra: 'Numerologia Fácil', autor: 'Regina Maria Azevedo', paginas: 'pp. 14-18' } },
  fonte: { obra: 'x', autor: 'y', edicao: 'z', natureza: 'Síntese em palavras próprias.' },
  mapa: {},
  secoes: [
    {
      id: 'presente',
      titulo: 'O que você vive agora (presente)',
      itens: [
        {
          rotulo: 'Ano Pessoal 9 – de 2026-03-05 a 2027-03-05',
          numero: 9,
          blocos: [{ tipo: 'negativo', titulo: 'Polaridade negativa', texto: 'Texto de síntese.', fonte }],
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
    { id: 'futuro', titulo: 'O que vem pela frente (futuro)', itens: [] },
  ],
};

describe('NumerologyReportView', () => {
  it('carrega o relatório sob demanda e mostra a fonte de cada trecho', async () => {
    (apiService.getNumerologyReport as jest.Mock).mockResolvedValue(report);
    render(<NumerologyReportView />);
    expect(apiService.getNumerologyReport).not.toHaveBeenCalled();

    await userEvent.click(screen.getByRole('button', { name: /ver relatório detalhado/i }));

    await waitFor(() => expect(screen.getByText('Relatório detalhado de Ana Maria Lima')).toBeInTheDocument());
    expect(screen.getByText('O que você vive agora (presente)')).toBeInTheDocument();
    expect(screen.getByText('Texto de síntese.')).toBeInTheDocument();
    expect(screen.getByText(/pp\. 34-35/)).toBeInTheDocument();
    expect(screen.getByText('Por que a tabela pitagórica')).toBeInTheDocument();
    expect(screen.getByText(/pp\. 14-18/)).toBeInTheDocument();
    expect(screen.getByText('Nenhum período nesta fase.')).toBeInTheDocument();
    // texto do sistema: perguntas em lista, sem citação de livro
    expect(screen.getByText('Primeira pergunta?')).toBeInTheDocument();
    expect(screen.getByText('Segunda pergunta?')).toBeInTheDocument();
    expect(screen.getByText(/texto do sistema/i)).toBeInTheDocument();
  });

  it('mostra erro e permite tentar de novo', async () => {
    (apiService.getNumerologyReport as jest.Mock).mockRejectedValue(new Error('falha'));
    render(<NumerologyReportView />);
    await userEvent.click(screen.getByRole('button', { name: /ver relatório detalhado/i }));
    await waitFor(() => expect(screen.getByText(/não foi possível montar o relatório/i)).toBeInTheDocument());
    expect(screen.getByRole('button', { name: /ver relatório detalhado/i })).toBeEnabled();
  });

  it('gera a interpretação da IA sob demanda e mostra o aviso de fonte', async () => {
    (apiService.getNumerologyReport as jest.Mock).mockResolvedValue(report);
    (apiService.getNumerologyReportInterpretation as jest.Mock).mockResolvedValue({
      interpretacao: '## Quem você é\n\nVocê busca liberdade (Machado, p. 39).',
      descartados: 1,
      gerado_por: 'openai',
      fontes: [{ id: 'F1', citacao: 'Machado, p. 39', obra: 'x' }],
    });
    render(<NumerologyReportView />);
    await userEvent.click(screen.getByRole('button', { name: /ver relatório detalhado/i }));
    await waitFor(() => expect(screen.getByText('Interpretação da numeróloga (IA)')).toBeInTheDocument());
    expect(apiService.getNumerologyReportInterpretation).not.toHaveBeenCalled();

    await userEvent.click(screen.getByRole('button', { name: /pedir a interpretação/i }));
    await waitFor(() => expect(screen.getByRole('heading', { name: 'Quem você é' })).toBeInTheDocument());
    expect(screen.getByText(/Você busca liberdade \(Machado, p\. 39\)\./)).toBeInTheDocument();
    expect(screen.getByText(/1 descartado\)/)).toBeInTheDocument();
  });
});
