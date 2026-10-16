import { LUA_FAQ, MOON_SIGNS, PHASE_GUIDE, signBySlug } from '@/content/lua';
import { fmtInstant } from '@/lib/moon-calendar';

describe('conteúdo da Lua', () => {
  it('tem os 12 signos, com slugs únicos, sem acento e na ordem do zodíaco', () => {
    expect(MOON_SIGNS.map((s) => s.name)).toEqual([
      'Áries', 'Touro', 'Gêmeos', 'Câncer', 'Leão', 'Virgem',
      'Libra', 'Escorpião', 'Sagitário', 'Capricórnio', 'Aquário', 'Peixes',
    ]);
    const slugs = MOON_SIGNS.map((s) => s.slug);
    expect(new Set(slugs).size).toBe(12);
    slugs.forEach((s) => expect(s).toMatch(/^[a-z]+$/));
  });

  it('cada signo tem texto próprio e completo (nenhum repete o de outro)', () => {
    const leads = new Set<string>();
    const feelings = new Set<string>();
    for (const s of MOON_SIGNS) {
      expect(s.lead.length).toBeGreaterThan(40);
      expect(s.feelings.length).toBeGreaterThan(40);
      expect(s.daily).toHaveLength(3);
      expect(s.care.length).toBeGreaterThan(30);
      expect(s.lead).toContain(s.name);
      leads.add(s.lead);
      feelings.add(s.feelings);
    }
    expect(leads.size).toBe(12);
    expect(feelings.size).toBe(12);
  });

  it('encontra o signo pelo caminho da URL e rejeita os inválidos', () => {
    expect(signBySlug('lua-em-leao')?.name).toBe('Leão');
    expect(signBySlug('lua-em-escorpiao')?.name).toBe('Escorpião');
    expect(signBySlug('lua-em-xyz')).toBeUndefined();
    expect(signBySlug('leao')).toBeUndefined();
  });

  it('guia de fases e FAQ completos', () => {
    expect(PHASE_GUIDE.map((p) => p.nome)).toEqual(['Lua Nova', 'Lua Crescente', 'Quarto Crescente', 'Lua Cheia', 'Lua Minguante']);
    LUA_FAQ.forEach((f) => expect(f.q.endsWith('?')).toBe(true));
  });
});

describe('fmtInstant', () => {
  it('formata dia da semana, data e hora sem deslocar pelo fuso', () => {
    expect(fmtInstant('2026-10-16T18:30:00-03:00')).toBe('sex, 16/10 às 18h30');
    expect(fmtInstant('2026-10-18T07:00-03:00')).toBe('dom, 18/10 às 7h');
  });
  it('devolve o texto original se não for uma data', () => {
    expect(fmtInstant('lixo')).toBe('lixo');
  });
});
