import React from 'react';
import { render, screen, waitFor, fireEvent, act } from '@testing-library/react';

const getDailyGuidanceCalendar = jest.fn();
jest.mock('@/services/api', () => ({ apiService: { getDailyGuidanceCalendar: (...a: unknown[]) => getDailyGuidanceCalendar(...a) } }));
jest.mock('../../src/services/api', () => ({ apiService: { getDailyGuidanceCalendar: (...a: unknown[]) => getDailyGuidanceCalendar(...a) } }));

import { DailyGuidanceCalendar } from '@/components/daily-guidance-calendar';

const base = { amor: 0, trabalho: 0, dinheiro: 0, emocao: 0, comunicacao: 0, energia: 0 };
const labels = { amor: '', trabalho: '', dinheiro: '', emocao: '', comunicacao: '', energia: '' };
const day = (date: string, themes = {}, voc = false) => ({
  date, personal_day: 5, moon_sign: 'Leão', moon_phase: 'Lua Cheia',
  themes: { ...base, ...themes }, labels,
  void_of_course: { active: voc, ends_at: voc ? '14:00' : null }, convergences: [],
});

beforeEach(() => jest.clearAllMocks());

describe('DailyGuidanceCalendar', () => {
  it('mostra o mês, abre o detalhe do dia e navega entre meses', async () => {
    getDailyGuidanceCalendar.mockResolvedValue({
      start: '2026-10-30',
      days: [day('2026-10-30', { comunicacao: 0.8, dinheiro: -0.6 }, true), day('2026-10-31'), day('2026-11-01')],
    });
    render(<DailyGuidanceCalendar />);
    expect(await screen.findByText('outubro de 2026')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('gridcell', { name: /^30: Neutro, dia pessoal 5/ }));
    const region = screen.getByRole('region', { name: 'Detalhe do dia' });
    expect(region).toHaveTextContent('Dia pessoal 5');
    expect(region).toHaveTextContent('Lua Cheia em Leão');
    expect(region).toHaveTextContent('Lua fora de curso até 14:00');
    expect(region).toHaveTextContent('Bom para: conversas e negociações');
    expect(region).toHaveTextContent('Cuidado em: dinheiro e compras');
    fireEvent.click(screen.getByRole('button', { name: 'Próximo mês' }));
    expect(screen.getByText('novembro de 2026')).toBeInTheDocument();
    expect(screen.queryByRole('region', { name: 'Detalhe do dia' })).toBeNull();
    expect(screen.getByRole('button', { name: 'Próximo mês' })).toBeDisabled();
  });

  it('dias fora do período aparecem desativados e não são clicáveis', async () => {
    getDailyGuidanceCalendar.mockResolvedValue({ start: '2026-10-30', days: [day('2026-10-30')] });
    render(<DailyGuidanceCalendar />);
    await screen.findByText('outubro de 2026');
    expect(screen.queryByRole('gridcell', { name: /^1:/ })).toBeNull();
    expect(screen.getAllByRole('gridcell').some((c) => c.getAttribute('aria-disabled') === 'true')).toBe(true);
  });

  it('some quando a API falha', async () => {
    getDailyGuidanceCalendar.mockRejectedValue(new Error('x'));
    const { container } = render(<DailyGuidanceCalendar />);
    await waitFor(() => expect(getDailyGuidanceCalendar).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });
});

describe('DailyGuidanceCalendar: troca de dia (America/Sao_Paulo)', () => {
  beforeEach(() => {
    jest.useFakeTimers();
    jest.setSystemTime(new Date('2026-11-06T15:00:00Z'));
  });
  afterEach(() => jest.useRealTimers());

  it('busca de novo quando vira o dia', async () => {
    getDailyGuidanceCalendar.mockResolvedValue({ start: '2026-11-06', days: [day('2026-11-06')] });
    render(<DailyGuidanceCalendar />);
    await waitFor(() => expect(getDailyGuidanceCalendar).toHaveBeenCalledTimes(1));

    act(() => {
      jest.setSystemTime(new Date('2026-11-07T03:05:00Z'));
      jest.advanceTimersByTime(5 * 60 * 1000);
    });
    await waitFor(() => expect(getDailyGuidanceCalendar).toHaveBeenCalledTimes(2));
  });
});
