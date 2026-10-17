import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { LunarNodesSection } from '@/components/dashboard-sections/lunar-nodes-section';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getInterpretation: jest.fn() },
}));
jest.mock('@/i18n', () => ({ useLanguage: () => ({ language: 'pt' }) }));

const base = {
  name: 'Ana',
  sunSign: 'Gêmeos',
  moonSign: 'Touro',
  ascendant: 'Libra',
  northNodeSign: 'Touro',
  northNodeDegree: 17.8,
  southNodeSign: 'Escorpião',
  southNodeDegree: 17.8,
  saturnSign: 'Escorpião',
  saturnDegree: 22.7,
  chironSign: 'Gêmeos',
  chironDegree: 10.1,
};

const render_ = (over = {}) =>
  render(<LunarNodesSection userData={{ ...base, ...over } as never} onBack={() => {}} />);

const promptEnviado = () =>
  (apiService.getInterpretation as jest.Mock).mock.calls[0][0].custom_query as string;

beforeEach(() => {
  jest.clearAllMocks();
  (apiService.getInterpretation as jest.Mock).mockResolvedValue({ interpretation: 'Texto gerado.' });
});

it('envia à IA os signos reais do mapa', async () => {
  render_();
  await waitFor(() => expect(apiService.getInterpretation).toHaveBeenCalled());
  const prompt = promptEnviado();
  expect(prompt).toContain('Nodo Norte em Touro 17°');
  expect(prompt).toContain('Nodo Sul em Escorpião 17°');
  expect(prompt).toContain('Quíron em Gêmeos 10°');
});

it('sem nodos no mapa, avisa e não chama a IA nem inventa signos', async () => {
  render_({ northNodeSign: undefined, southNodeSign: undefined });
  expect(screen.getByText('Mapa sem dados dos nodos')).toBeInTheDocument();
  expect(screen.queryByText('Virgem')).not.toBeInTheDocument();
  expect(apiService.getInterpretation).not.toHaveBeenCalled();
});

it('sem Quíron, gera a leitura sem citar Quíron nos dados e esconde o cartão', async () => {
  render_({ chironSign: undefined, chironDegree: undefined });
  await waitFor(() => expect(apiService.getInterpretation).toHaveBeenCalled());
  const prompt = promptEnviado();
  expect(prompt).not.toContain('O Curador Ferido');
  expect(prompt).not.toContain('Onde está a ferida');
  expect(prompt).not.toContain('Áries 0°');
  expect(screen.queryByText('Quíron')).not.toBeInTheDocument();
});
