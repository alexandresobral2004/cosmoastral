import type { GuidanceTheme, GuidanceWeekDay } from '../services/api/daily-guidance-api';

export const THEME_NAMES: Record<GuidanceTheme, string> = {
  comunicacao: 'Conversas e negociações',
  trabalho: 'Trabalho e foco',
  amor: 'Amor e vínculos',
  dinheiro: 'Dinheiro e compras',
  emocao: 'Descanso e emoções',
  energia: 'Começar algo novo',
};

export type Tone = 'good' | 'neutral' | 'bad';

export const toneOf = (v: number): Tone => (v >= 0.2 ? 'good' : v > -0.2 ? 'neutral' : 'bad');

/** Nota geral do dia: média dos temas. */
export const dayScore = (d: GuidanceWeekDay): number => {
  const values = Object.values(d.themes);
  return values.reduce((a, b) => a + b, 0) / values.length;
};

/** Parse seguro de AAAA-MM-DD (sem deslocar o dia pelo fuso). */
export const parseISODate = (iso: string): Date => {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d);
};

export const weekdayShort = (iso: string): string =>
  ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'][parseISODate(iso).getDay()];

export const weekdayName = (iso: string): string =>
  ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'][parseISODate(iso).getDay()];

/** Melhor dia da semana para cada tema; só entra se a nota for favorável (>= 0,2). */
export const bestDays = (days: GuidanceWeekDay[], limit = 3) => {
  const themes = Object.keys(THEME_NAMES) as GuidanceTheme[];
  return themes
    .map((theme) => {
      const best = days.reduce((a, b) => (b.themes[theme] > a.themes[theme] ? b : a), days[0]);
      return { theme, day: best, value: best?.themes[theme] ?? -1 };
    })
    .filter((x) => x.day && x.value >= 0.2)
    .sort((a, b) => b.value - a.value)
    .slice(0, limit);
};

/** Dias que pedem atenção: Lua fora de curso ou algum tema em cautela forte. */
export const attentionDays = (days: GuidanceWeekDay[]) =>
  days
    .map((day) => {
      const worst = (Object.keys(day.themes) as GuidanceTheme[]).reduce((a, b) =>
        day.themes[b] < day.themes[a] ? b : a,
      );
      const reasons: string[] = [];
      if (day.void_of_course.active) {
        reasons.push(`Lua fora de curso${day.void_of_course.ends_at ? ` até ${day.void_of_course.ends_at}` : ''}`);
      }
      if (day.themes[worst] <= -0.3) reasons.push(`Cuidado em ${THEME_NAMES[worst].toLowerCase()}`);
      return { day, reasons };
    })
    .filter((x) => x.reasons.length > 0);

export interface MonthCell {
  iso: string;
  day: number;
  data: GuidanceWeekDay | null; // null = fora do período calculado (passado ou além do limite)
}

export interface MonthGrid {
  key: string; // AAAA-MM
  label: string; // "outubro de 2026"
  weeks: Array<Array<MonthCell | null>>; // null = espaço antes do dia 1 / depois do último
}

const pad = (n: number) => String(n).padStart(2, '0');

/** Agrupa os dias calculados em grades mensais (semana começando no domingo). */
export const buildMonthGrids = (days: GuidanceWeekDay[]): MonthGrid[] => {
  const byDate = new Map(days.map((d) => [d.date, d]));
  const months = Array.from(new Set(days.map((d) => d.date.slice(0, 7))));
  return months.map((key) => {
    const [y, m] = key.split('-').map(Number);
    const total = new Date(y, m, 0).getDate();
    const firstWeekday = new Date(y, m - 1, 1).getDay();
    const cells: Array<MonthCell | null> = Array(firstWeekday).fill(null);
    for (let d = 1; d <= total; d++) {
      const iso = `${key}-${pad(d)}`;
      cells.push({ iso, day: d, data: byDate.get(iso) ?? null });
    }
    while (cells.length % 7 !== 0) cells.push(null);
    const weeks: Array<Array<MonthCell | null>> = [];
    for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7));
    const label = new Date(y, m - 1, 1).toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' });
    return { key, label, weeks };
  });
};
