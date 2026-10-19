import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { KarmicDebts } from '@/components/numerology/karmic-debts';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getKarmicDebts: jest.fn(), interpretKarmicDebt: jest.fn() },
}));

const fonte = { obra: 'O Livro da Numerologia', autor: 'Joy Woodward', paginas: 'p. 27' };
const debt = (over = {}) => ({
  numero: 16,
  fracao: '16/7',
  tema: 'Amor, comunicação e ciúme',
  origens: ['Eu Íntimo', 'Dia do nascimento'],
  blocos: [
    { titulo: 'Dívida 16/7: Amor, comunicação e ciúme', texto: 'Surge da irresponsabilidade com o amor.', fonte },
    { titulo: 'A lição', texto: 'Superar o ciúme.', fonte },
  ],
  estado: 'ausente',
  ...over,
});
const data = (dividas: unknown[]) => ({
  conceito: { titulo: 'O que é a dívida cármica', texto: 'Nasce das escolhas de uma vida anterior.', fonte },
  dividas,
});

beforeEach(() => {
  jest.clearAllMocks();
});

describe('KarmicDebts', () => {
  it('mostra o texto da obra e onde a dívida aparece, sem gerar nada até a pessoa pedir', async () => {
    (apiService.getKarmicDebts as jest.Mock).mockResolvedValue(data([debt()]));
    render(<KarmicDebts />);

    expect(await screen.findByRole('heading', { name: /dívida cármica 16\/7/i })).toBeInTheDocument();
    expect(screen.getByText(/Eu Íntimo, Dia do nascimento/)).toBeInTheDocument();
    expect(screen.getByText('Surge da irresponsabilidade com o amor.')).toBeInTheDocument();
    expect(screen.queryByText('Woodward, p. 27')).toBeNull();
    expect(screen.getByRole('button', { name: /gerar a interpretação da 16\/7/i })).toBeEnabled();
    expect(apiService.interpretKarmicDebt).not.toHaveBeenCalled();
  });

  it('gera a interpretação só da dívida clicada e troca o botão pelo texto', async () => {
    (apiService.getKarmicDebts as jest.Mock).mockResolvedValue(data([debt(), debt({ numero: 13, fracao: '13/4', tema: 'Trabalho e disciplina', origens: ['Caminho do Destino'] })]));
    (apiService.interpretKarmicDebt as jest.Mock).mockResolvedValue(
      debt({ estado: 'pronta', texto: 'Você é convidado a falar com franqueza (Woodward, p. 27).', descartados: 1 }));
    render(<KarmicDebts />);

    await userEvent.click((await screen.findAllByRole('button', { name: /gerar a interpretação/i }))[0]);
    expect(apiService.interpretKarmicDebt).toHaveBeenCalledWith(16);
    expect(await screen.findByText(/falar com franqueza/)).toBeInTheDocument();
    expect(screen.queryByText(/Woodward/)).toBeNull(); // a citação do texto salvo não aparece
    expect(screen.getByText(/1 descartado\)/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /gerar a interpretação da 16\/7/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /gerar a interpretação da 13\/4/i })).toBeInTheDocument();
  });

  it('oferece atualizar quando o mapa mudou e avisa quando falha', async () => {
    (apiService.getKarmicDebts as jest.Mock).mockResolvedValue(data([debt({ estado: 'desatualizada', texto: 'Texto antigo.' })]));
    (apiService.interpretKarmicDebt as jest.Mock).mockRejectedValue(new Error('x'));
    render(<KarmicDebts />);

    expect(await screen.findByText('Texto antigo.')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /atualizar a interpretação da 16\/7/i }));
    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(/não foi possível escrever/i));
    expect(screen.getByRole('button', { name: /atualizar a interpretação da 16\/7/i })).toBeEnabled();
  });

  it('não mostra nada quando o mapa não tem dívida cármica', async () => {
    (apiService.getKarmicDebts as jest.Mock).mockResolvedValue(data([]));
    const { container } = render(<KarmicDebts />);
    await waitFor(() => expect(apiService.getKarmicDebts).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });
});
