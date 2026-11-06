import React from 'react';
import { render, screen, waitFor, fireEvent, act } from '@testing-library/react';

const getDailyGuidance = jest.fn();
const getDailyGuidanceWeek = jest.fn();
const sendDailyGuidanceFeedback = jest.fn();

jest.mock('@/services/api', () => ({
  apiService: {
    getDailyGuidance: (...a: unknown[]) => getDailyGuidance(...a),
    getDailyGuidanceWeek: (...a: unknown[]) => getDailyGuidanceWeek(...a),
    sendDailyGuidanceFeedback: (...a: unknown[]) => sendDailyGuidanceFeedback(...a),
  },
}));
jest.mock('../../src/services/api', () => ({
  apiService: {
    getDailyGuidance: (...a: unknown[]) => getDailyGuidance(...a),
    getDailyGuidanceWeek: (...a: unknown[]) => getDailyGuidanceWeek(...a),
    sendDailyGuidanceFeedback: (...a: unknown[]) => sendDailyGuidanceFeedback(...a),
  },
}));

import { DailyGuidanceCard } from '@/components/daily-guidance-card';
import { DailyGuidanceWeek } from '@/components/daily-guidance-week';

const themes = { amor: 0.1, trabalho: 0.5, dinheiro: -0.5, emocao: 0, comunicacao: 0.8, energia: 0.3 };
const labels = {
  amor: 'Neutro', trabalho: 'Muito favorável', dinheiro: 'Cautela',
  emocao: 'Neutro', comunicacao: 'Muito favorável', energia: 'Favorável',
};
const guidance = {
  date: '2026-10-16',
  personal: { year: 4, month: 5, day: 3, universal_day: 9 },
  sky: { moon_sign: 'Capricórnio', moon_phase: 'Lua Nova', void_of_course: { active: true, ends_at: '16:30' }, mercury_retrograde: false },
  themes, labels,
  convergences: [{ theme: 'comunicacao', why: 'dia pessoal 3 com Mercúrio em trígono' }],
  tensions: [],
  texto: {
    clima: 'Dia bom para conversar.',
    acoes: [{ tipo: 'fazer', texto: 'Escreva as mensagens pendentes.' }, { tipo: 'evitar', texto: 'Adie compras grandes.' }],
    gerado_por: 'modelo',
  },
  helpful: null,
  dashboard: {
    energy: { score: 7.5, label: 'Favorável' },
    moon: {
      sign: 'Capricórnio', phase: 'Lua Nova', element: 'terra', ruler: 'Saturno',
      element_themes: ['trabalho', 'dinheiro'], void_of_course: { active: true, ends_at: '16:30' },
    },
    areas: {
      amor: { score: 5, label: 'Neutro' },
      carreira: { score: 8, label: 'Muito favorável' },
      saude: { score: 6, label: 'Favorável' },
      familia: { score: 5, label: 'Neutro' },
    },
    planets: [{ planet: 'Mercúrio', sign: 'Libra', degree: 3, retrograde: false }],
  },
};

beforeEach(() => jest.clearAllMocks());

describe('DailyGuidanceCard', () => {
  it('mostra clima, números pessoais, ações, temas com rótulo e aviso de Lua fora de curso', async () => {
    getDailyGuidance.mockResolvedValue(guidance);
    render(<DailyGuidanceCard />);
    expect(await screen.findByText('Dia bom para conversar.')).toBeInTheDocument();
    expect(screen.getByText('Dia pessoal').previousSibling).toHaveTextContent('3');
    expect(screen.getByText(/Lua fora de curso até 16:30/)).toBeInTheDocument();
    expect(screen.getByText('Escreva as mensagens pendentes.')).toBeInTheDocument();
    expect(screen.getByText('Cautela')).toBeInTheDocument(); // cor nunca vai sozinha
    expect(screen.getByText(/Convergência: comunicação/)).toBeInTheDocument();
    expect(screen.getByText(/não substitui aconselhamento profissional/)).toBeInTheDocument();
  });

  it('entrega a leitura ao painel e mostra o aviso se Mercúrio está retrógrado', async () => {
    const onGuidance = jest.fn();
    const retro = { ...guidance, sky: { ...guidance.sky, mercury_retrograde: true } };
    getDailyGuidance.mockResolvedValue(retro);
    render(<DailyGuidanceCard onGuidance={onGuidance} />);
    expect(await screen.findByText(/Mercúrio retrógrado/)).toBeInTheDocument();
    expect(onGuidance).toHaveBeenCalledWith(retro);
  });

  it('com Mercúrio direto não mostra o aviso', async () => {
    const onGuidance = jest.fn();
    getDailyGuidance.mockResolvedValue(guidance);
    render(<DailyGuidanceCard onGuidance={onGuidance} />);
    await screen.findByText('Dia bom para conversar.');
    expect(onGuidance).toHaveBeenCalledWith(guidance);
    expect(screen.queryByText(/Mercúrio retrógrado/)).toBeNull();
  });

  it('avisa o painel com null quando não há leitura (sem mapa)', async () => {
    const onGuidance = jest.fn();
    getDailyGuidance.mockRejectedValue(new Error('404'));
    render(<DailyGuidanceCard onGuidance={onGuidance} />);
    await waitFor(() => expect(onGuidance).toHaveBeenCalledWith(null));
  });

  it('envia a avaliação e marca o botão', async () => {
    getDailyGuidance.mockResolvedValue(guidance);
    sendDailyGuidanceFeedback.mockResolvedValue({ ok: true });
    render(<DailyGuidanceCard />);
    const btn = await screen.findByRole('button', { name: 'Foi útil' });
    fireEvent.click(btn);
    await waitFor(() => expect(sendDailyGuidanceFeedback).toHaveBeenCalledWith('2026-10-16', true));
    expect(btn).toHaveAttribute('aria-pressed', 'true');
  });

  it('não quebra nem mostra erro quando a API falha (usuário sem mapa)', async () => {
    getDailyGuidance.mockRejectedValue(new Error('404'));
    const { container } = render(<DailyGuidanceCard />);
    await waitFor(() => expect(container.querySelector('.dg-skeleton')).toBeNull());
    expect(container).toBeEmptyDOMElement();
  });

  it('mostra esqueleto enquanto carrega', () => {
    getDailyGuidance.mockReturnValue(new Promise(() => {}));
    render(<DailyGuidanceCard />);
    expect(screen.getByLabelText('Carregando orientação do dia')).toBeInTheDocument();
  });
});

describe('DailyGuidanceWeek', () => {
  const day = (date: string, t: Partial<typeof themes>, voc = false) => ({
    date, personal_day: 1, themes: { ...themes, ...t }, labels,
    void_of_course: { active: voc, ends_at: voc ? '14:00' : null }, convergences: [],
  });

  it('mostra 7 dias, melhores dias e atenção', async () => {
    getDailyGuidanceWeek.mockResolvedValue({
      days: [0, 1, 2, 3, 4, 5, 6].map((i) => day(`2026-10-${16 + i}`, i === 3 ? { comunicacao: 0.95 } : {}, i === 2)),
    });
    render(<DailyGuidanceWeek />);
    expect(await screen.findByText('Sua semana')).toBeInTheDocument();
    expect(screen.getAllByRole('listitem').length).toBeGreaterThanOrEqual(7);
    expect(screen.getByText('Melhores dias para…')).toBeInTheDocument();
    expect(screen.getByText('Atenção')).toBeInTheDocument();
    expect(screen.getByText(/Lua fora de curso até 14:00/)).toBeInTheDocument();
  });

  it('some quando a API falha', async () => {
    getDailyGuidanceWeek.mockRejectedValue(new Error('x'));
    const { container } = render(<DailyGuidanceWeek />);
    await waitFor(() => expect(getDailyGuidanceWeek).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });
});

describe('troca de dia (America/Sao_Paulo)', () => {
  const CINCO_MIN = 5 * 60 * 1000;

  beforeEach(() => {
    jest.useFakeTimers();
    jest.setSystemTime(new Date('2026-11-06T15:00:00Z')); // 12h de 6/11 em Brasília
  });
  afterEach(() => jest.useRealTimers());

  const virarParaODiaSeguinte = () =>
    act(() => {
      jest.setSystemTime(new Date('2026-11-07T03:05:00Z')); // 00:05 de 7/11 em Brasília
      jest.advanceTimersByTime(CINCO_MIN);
    });

  it('o card busca de novo quando vira o dia', async () => {
    getDailyGuidance.mockResolvedValue(guidance);
    render(<DailyGuidanceCard />);
    await screen.findByText('Dia bom para conversar.');
    expect(getDailyGuidance).toHaveBeenCalledTimes(1);

    virarParaODiaSeguinte();
    await waitFor(() => expect(getDailyGuidance).toHaveBeenCalledTimes(2));
  });

  it('o card não busca de novo enquanto o dia é o mesmo', async () => {
    getDailyGuidance.mockResolvedValue(guidance);
    render(<DailyGuidanceCard />);
    await screen.findByText('Dia bom para conversar.');
    act(() => jest.advanceTimersByTime(CINCO_MIN));
    expect(getDailyGuidance).toHaveBeenCalledTimes(1);
  });

  it('a semana busca de novo quando vira o dia', async () => {
    getDailyGuidanceWeek.mockResolvedValue({ days: [] });
    render(<DailyGuidanceWeek />);
    await waitFor(() => expect(getDailyGuidanceWeek).toHaveBeenCalledTimes(1));

    virarParaODiaSeguinte();
    await waitFor(() => expect(getDailyGuidanceWeek).toHaveBeenCalledTimes(2));
  });
});
