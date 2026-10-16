import {
  parseYMD, personalDay, personalMonth, personalYear, reduceNumber, universalDay,
} from '@/utils/numerology-cycles';

const birth = parseYMD('1990-08-15')!;
const today = parseYMD('2026-10-16')!;

describe('ciclos numerológicos (mesmos casos do backend)', () => {
  it('bate com os valores conferidos no backend para 15/08/1990 em 16/10/2026', () => {
    expect(personalYear(birth, 2026).number).toBe(6);
    expect(personalMonth(birth, 2026, 10).number).toBe(7);
    expect(personalDay(birth, today).number).toBe(5);
    expect(universalDay(today).number).toBe(9);
  });

  it('preserva mestres e encadeia pelo reduzido', () => {
    expect(reduceNumber(11, true)).toBe(11);
    expect(reduceNumber(11, false)).toBe(2);
    expect(reduceNumber(29, true)).toBe(11);
    expect(reduceNumber(38, true)).toBe(11);
    expect(reduceNumber(15, true)).toBe(6);
  });

  it('dia pessoal fica sempre entre 1 e 9 (reduzido) ao longo de um mês', () => {
    for (let d = 1; d <= 28; d++) {
      const c = personalDay(birth, { year: 2026, month: 2, day: d });
      expect(c.reduced).toBeGreaterThanOrEqual(1);
      expect(c.reduced).toBeLessThanOrEqual(9);
    }
  });

  it('ano pessoal muda na virada do ano', () => {
    expect(personalYear(birth, 2026).number).not.toBe(personalYear(birth, 2027).number);
  });

  it('valida datas', () => {
    expect(parseYMD('1990-02-30')).toBeNull();
    expect(parseYMD('15/08/1990')).toBeNull();
    expect(parseYMD('')).toBeNull();
    expect(parseYMD('2024-02-29')).not.toBeNull();
  });
});
