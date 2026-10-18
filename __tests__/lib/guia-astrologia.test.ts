import { getGuia, listSlugs } from '@/lib/guia-astrologia';

const slugs = listSlugs();

it('gera as 147 páginas: 12 ascendentes, 12 casas, 120 planetas nas casas e 3 conceitos', () => {
  expect(slugs).toHaveLength(147);
  expect(new Set(slugs).size).toBe(147);
  expect(slugs).toContain('ascendente-em-aquario');
  expect(slugs).toContain('sol-na-casa-10');
  expect(slugs).toContain('casa-12');
});

it('slug desconhecido não vira página', () => {
  expect(getGuia('ascendente-em-ofiuco')).toBeNull();
  expect(getGuia('sol-na-casa-13')).toBeNull();
  expect(getGuia('qualquer-coisa')).toBeNull();
});

describe.each(slugs)('%s', (slug) => {
  const g = getGuia(slug)!;

  it('tem título, descrição e ao menos um bloco com fonte', () => {
    expect(g.titulo.length).toBeGreaterThan(10);
    expect(g.descricao.length).toBeGreaterThan(30);
    expect(g.blocos.length).toBeGreaterThan(0);
  });

  it('todo item tem resumo, citação curta (até 20 palavras) e fonte identificada', () => {
    for (const b of g.blocos) {
      expect(b.itens.length).toBeGreaterThan(0);
      for (const it of b.itens) {
        // Quadrantes têm só um rótulo na fonte ("Identidade pessoal."): resumo curto de propósito, sem encher.
        expect(it.resumo.trim().length).toBeGreaterThan(5);
        expect(it.citacao.split(/\s+/).length).toBeLessThanOrEqual(20);
        expect(it.quem).toBeTruthy();
        expect(it.obra).toBeTruthy();
        // Livro: precisa de página. Site: precisa de link.
        expect(Boolean(it.pagina) || Boolean(it.url)).toBe(true);
        if (it.url) expect(it.url).toMatch(/^https:\/\/cafeastrology\.com\//);
      }
    }
  });

  it('os links internos de "veja também" apontam para páginas que existem', () => {
    for (const l of g.veja) {
      const alvo = l.href.replace('/guia-astrologia/', '');
      expect(slugs).toContain(alvo);
    }
  });
});

it('ascendente e casa trazem o livro (com página impressa) e o site', () => {
  const asc = getGuia('ascendente-em-aquario')!;
  const quem = asc.blocos.flatMap((b) => b.itens.map((i) => i.quem));
  expect(quem).toEqual(['Joanna Martine Woolfolk', 'Cafe Astrology']);
  expect(asc.blocos[0].itens[0].pagina).toBe('p. 234');
  expect(getGuia('casa-10')!.blocos[0].itens[0].pagina).toBe('p. 297');
});
