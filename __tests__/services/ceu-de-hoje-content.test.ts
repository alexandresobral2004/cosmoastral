import { ASPECT_MEANING, FAQ, MOON_PHASE, MOON_SIGN, PLANET_ROLE, UNIVERSAL_DAY } from '@/content/ceu-de-hoje';

describe('conteúdo da página Céu de hoje', () => {
  it('cobre os 12 signos, 10 astros, 5 aspectos e todos os números do dia', () => {
    expect(Object.keys(MOON_SIGN)).toHaveLength(12);
    expect(Object.keys(PLANET_ROLE)).toHaveLength(10);
    expect(Object.keys(ASPECT_MEANING).sort()).toEqual(['conjunção', 'oposição', 'quadratura', 'sextil', 'trígono']);
    for (const n of [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]) expect(UNIVERSAL_DAY[n]).toBeTruthy();
  });

  it('cobre as 8 fases que o backend devolve', () => {
    const fases = ['Lua Nova', 'Lua Crescente', 'Quarto Crescente', 'Lua Crescente Gibosa',
      'Lua Cheia', 'Lua Minguante Gibosa', 'Quarto Minguante', 'Lua Minguante'];
    for (const f of fases) expect(MOON_PHASE[f]).toBeTruthy();
  });

  it('nomes de aspecto batem com os do backend e FAQ não tem item vazio', () => {
    for (const k of Object.keys(ASPECT_MEANING)) expect(ASPECT_MEANING[k].nome.toLowerCase()).toBe(k);
    expect(FAQ.length).toBeGreaterThanOrEqual(3);
    FAQ.forEach((f) => { expect(f.q.endsWith('?')).toBe(true); expect(f.a.length).toBeGreaterThan(40); });
  });
});
