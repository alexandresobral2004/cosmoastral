import { montarIscaCeu, type Sky } from '@/lib/sky-today';

const CEU: Sky = {
  date: '2026-11-16',
  positions: [
    { planet: 'Sol', sign: 'Escorpião', degree: 25.1, retrograde: false },
    { planet: 'Lua', sign: 'Touro', degree: 3, retrograde: false },
  ],
  moon: { sign: 'Touro', phase: 'Lua Crescente' },
  void_of_course: { active: false, ends_at_utc: null },
  aspects: [{ a: 'Vênus', b: 'Marte', aspect: 'trígono', orb: 1.2 }],
  universal_day: 7,
  mercury_retrograde: false,
};

describe('montarIscaCeu', () => {
  it('não mostra a isca quando não há dado do céu', () => {
    expect(montarIscaCeu(null)).toBeNull();
  });

  it('resume a Lua e o Sol do dia em um título', () => {
    const isca = montarIscaCeu(CEU);
    expect(isca?.titulo).toBe('Lua Crescente em Touro e Sol em Escorpião');
  });

  it('traz o primeiro aspecto em linguagem simples', () => {
    const isca = montarIscaCeu(CEU);
    expect(isca?.aspecto).toBe('Vênus em trígono com Marte');
  });

  it('não inventa aspecto quando o dia não tem nenhum', () => {
    const isca = montarIscaCeu({ ...CEU, aspects: [] });
    expect(isca?.aspecto).toBeNull();
  });

  it('lista a posição de cada planeta e marca os retrógrados', () => {
    const isca = montarIscaCeu({
      ...CEU,
      positions: [...CEU.positions, { planet: 'Mercúrio', sign: 'Sagitário', degree: 4, retrograde: true }],
    });
    expect(isca?.planetas).toEqual([
      'Sol em Escorpião',
      'Lua em Touro',
      'Mercúrio em Sagitário (retrógrado)',
    ]);
  });

  it('informa a data do dia no formato dd/mm', () => {
    expect(montarIscaCeu(CEU)?.data).toBe('16/11');
  });
});
