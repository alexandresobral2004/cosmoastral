import { ehPeriodo, getHoroscopoLista, getHoroscopoSigno, PERIODOS, SIGNOS, signoPorSlug, urlHoroscopo } from '@/lib/horoscope';

describe('horóscopo do blog (lib)', () => {
  afterEach(() => jest.restoreAllMocks());

  it('tem os 12 signos na ordem do zodíaco, com o mesmo slug do backend', () => {
    expect(SIGNOS.map((s) => s.slug)).toEqual(['aries', 'touro', 'gemeos', 'cancer', 'leao', 'virgem', 'libra', 'escorpiao',
      'sagitario', 'capricornio', 'aquario', 'peixes']);
    expect(signoPorSlug('escorpiao')?.nome).toBe('Escorpião');
    expect(signoPorSlug('dragao')).toBeUndefined();
  });

  it('os símbolos dos signos usam o seletor de texto (não viram emoji colorido)', () => {
    expect(SIGNOS.every((s) => s.glifo.endsWith('︎'))).toBe(true);
  });

  it('aceita só diário, semanal e mensal', () => {
    expect(Object.keys(PERIODOS)).toEqual(['diario', 'semanal', 'mensal']);
    expect(ehPeriodo('semanal')).toBe(true);
    expect(ehPeriodo('anual')).toBe(false);
    expect(urlHoroscopo('mensal', 'libra')).toBe('https://www.cosmoastral.com.br/blog/horoscopo/mensal/libra');
  });

  it('devolve null quando o backend recusa ou está fora do ar', async () => {
    global.fetch = jest.fn().mockResolvedValue({ ok: false }) as unknown as typeof fetch;
    expect(await getHoroscopoLista('diario')).toBeNull();
    global.fetch = jest.fn().mockRejectedValue(new Error('offline')) as unknown as typeof fetch;
    expect(await getHoroscopoSigno('diario', 'libra')).toBeNull();
  });
});
