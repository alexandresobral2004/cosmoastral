/**
 * Ciclos numerológicos pessoais (mesmo método do backend: backend/app/services/numerology_cycles.py).
 * Ano = dia + mês de nascimento + ano corrente; Mês = ano pessoal + mês; Dia = mês pessoal + dia.
 * Mestres (11, 22, 33) ficam em `number`; os ciclos seguintes encadeiam pelo `reduced`.
 */
export interface Cycle {
  number: number;
  reduced: number;
  isMaster: boolean;
}

const MASTERS = [11, 22, 33];

export const reduceNumber = (n: number, keepMasters: boolean): number => {
  if (keepMasters && MASTERS.includes(n)) return n;
  while (n > 9) {
    n = String(n).split('').reduce((a, d) => a + Number(d), 0);
    if (keepMasters && MASTERS.includes(n)) return n;
  }
  return n;
};

const cycle = (total: number): Cycle => {
  const number = reduceNumber(total, true);
  return { number, reduced: reduceNumber(total, false), isMaster: MASTERS.includes(number) };
};

const r = (n: number) => reduceNumber(n, false);

export interface YMD { year: number; month: number; day: number }

export const parseYMD = (iso: string): YMD | null => {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (!m) return null;
  const [year, month, day] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const d = new Date(year, month - 1, day);
  if (d.getFullYear() !== year || d.getMonth() !== month - 1 || d.getDate() !== day) return null;
  return { year, month, day };
};

export const personalYear = (birth: YMD, year: number): Cycle => cycle(r(birth.day) + r(birth.month) + r(year));

export const personalMonth = (birth: YMD, year: number, month: number): Cycle =>
  cycle(personalYear(birth, year).reduced + r(month));

export const personalDay = (birth: YMD, target: YMD): Cycle =>
  cycle(personalMonth(birth, target.year, target.month).reduced + r(target.day));

export const universalDay = (target: YMD): Cycle => cycle(r(target.day) + r(target.month) + r(target.year));
