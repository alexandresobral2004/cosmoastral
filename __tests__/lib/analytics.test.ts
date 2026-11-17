import { track } from '@/lib/analytics';

describe('track (Umami)', () => {
  afterEach(() => {
    delete (window as { umami?: unknown }).umami;
  });

  it('envia o nome do evento e as propriedades ao Umami quando ele está carregado', () => {
    const umamiTrack = jest.fn();
    (window as { umami?: unknown }).umami = { track: umamiTrack };

    track('mini_mapa_enviado', { kind: 'numerology', source: 'blog-teste' });

    expect(umamiTrack).toHaveBeenCalledWith('mini_mapa_enviado', { kind: 'numerology', source: 'blog-teste' });
  });

  it('não faz nada quando o script do Umami não foi carregado', () => {
    expect(() => track('cta_entrar', { local: 'hero' })).not.toThrow();
  });

  it('não quebra a tela quando o Umami lança erro', () => {
    (window as { umami?: unknown }).umami = { track: () => { throw new Error('bloqueado'); } };

    expect(() => track('login')).not.toThrow();
  });
});
