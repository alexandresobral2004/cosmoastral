import type { GuidanceWeekDay } from '@/services/api/daily-guidance-api';
import {
  attentionDays, bestDays, dayScore, parseISODate, toneOf, weekdayName, weekdayShort,
} from '@/utils/guidance-week';

const base = { amor: 0, trabalho: 0, dinheiro: 0, emocao: 0, comunicacao: 0, energia: 0 };
const labels = { amor: '', trabalho: '', dinheiro: '', emocao: '', comunicacao: '', energia: '' };
const mk = (date: string, themes: Partial<typeof base> = {}, voc = false): GuidanceWeekDay => ({
  date,
  personal_day: 1,
  themes: { ...base, ...themes },
  labels,
  void_of_course: { active: voc, ends_at: voc ? '16:30' : null },
  convergences: [],
});

describe('guidance-week', () => {
  it('classifica o tom pelos mesmos limites do backend', () => {
    expect(toneOf(0.2)).toBe('good');
    expect(toneOf(0.19)).toBe('neutral');
    expect(toneOf(-0.19)).toBe('neutral');
    expect(toneOf(-0.2)).toBe('bad');
  });

  it('não desloca o dia pelo fuso horário', () => {
    const d = parseISODate('2026-10-16');
    expect(d.getDate()).toBe(16);
    expect(weekdayName('2026-10-16')).toBe('sex');
    expect(weekdayShort('2026-10-18')).toBe('D');
  });

  it('média dos temas é a nota do dia', () => {
    expect(dayScore(mk('2026-10-16', { amor: 0.6, trabalho: 0.6 }))).toBeCloseTo(0.2);
  });

  it('escolhe o melhor dia de cada tema e ignora temas sem dia favorável', () => {
    const days = [
      mk('2026-10-16', { comunicacao: 0.3 }),
      mk('2026-10-17', { comunicacao: 0.8, amor: 0.5 }),
      mk('2026-10-18', { amor: 0.1 }),
    ];
    const best = bestDays(days);
    expect(best[0]).toMatchObject({ theme: 'comunicacao' });
    expect(best[0].day.date).toBe('2026-10-17');
    expect(best.map((b) => b.theme)).not.toContain('dinheiro');
    expect(best.length).toBeLessThanOrEqual(3);
  });

  it('lista dias de atenção por Lua fora de curso ou tema em cautela forte', () => {
    const days = [mk('2026-10-16'), mk('2026-10-17', {}, true), mk('2026-10-18', { dinheiro: -0.5 })];
    const att = attentionDays(days);
    expect(att.map((a) => a.day.date)).toEqual(['2026-10-17', '2026-10-18']);
    expect(att[0].reasons[0]).toContain('fora de curso');
    expect(att[1].reasons[0]).toContain('dinheiro');
  });

  it('semana sem favoráveis nem avisos devolve listas vazias', () => {
    const days = [mk('2026-10-16'), mk('2026-10-17')];
    expect(bestDays(days)).toEqual([]);
    expect(attentionDays(days)).toEqual([]);
  });
});

import { buildMonthGrids } from '@/utils/guidance-week';

describe('buildMonthGrids', () => {
  it('monta a grade com espaços antes do dia 1 e dias fora do período desativados', () => {
    // 01/10/2026 é quinta-feira (índice 4): 4 espaços antes do dia 1
    const days = [mk('2026-10-16'), mk('2026-10-17'), mk('2026-11-02')];
    const grids = buildMonthGrids(days);
    expect(grids.map((g) => g.key)).toEqual(['2026-10', '2026-11']);
    const oct = grids[0];
    expect(oct.weeks.every((w) => w.length === 7)).toBe(true);
    expect(oct.weeks[0].slice(0, 4)).toEqual([null, null, null, null]);
    expect(oct.weeks[0][4]).toMatchObject({ day: 1, data: null });
    const all = oct.weeks.flat().filter(Boolean) as Array<{ day: number; data: unknown }>;
    expect(all).toHaveLength(31);
    expect(all.find((c) => c.day === 16)!.data).not.toBeNull();
    expect(all.find((c) => c.day === 20)!.data).toBeNull();
  });

  it('fevereiro bissexto tem 29 dias e a lista vazia não gera grade', () => {
    const feb = buildMonthGrids([mk('2028-02-10')])[0];
    expect((feb.weeks.flat().filter(Boolean) as unknown[]).length).toBe(29);
    expect(buildMonthGrids([])).toEqual([]);
  });
});
