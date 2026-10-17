import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ShareButtons, shareLinks } from '@/components/share-buttons';

const URL_ART = 'https://www.cosmoastral.com.br/blog/lua-cheia-em-touro';
const TITULO = 'Lua cheia em Touro: o que fazer & evitar?';

describe('ShareButtons', () => {
  afterEach(() => {
    delete (navigator as unknown as Record<string, unknown>).share;
    delete (navigator as unknown as Record<string, unknown>).clipboard;
  });

  it('monta os links de cada rede com o endereço e o título codificados', () => {
    const byId = Object.fromEntries(shareLinks(URL_ART, TITULO).map((l) => [l.id, l.href]));
    expect(byId.whatsapp).toBe(`https://wa.me/?text=${encodeURIComponent(`${TITULO} ${URL_ART}`)}`);
    expect(byId.facebook).toBe(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(URL_ART)}`);
    expect(byId.x).toContain(`url=${encodeURIComponent(URL_ART)}`);
    expect(byId.x).toContain(`text=${encodeURIComponent(TITULO)}`);
    expect(byId.linkedin).toContain(encodeURIComponent(URL_ART));
    expect(byId.telegram).toContain('t.me/share/url');
    expect(byId.email.startsWith('mailto:?subject=')).toBe(true);
  });

  it('mostra as redes abrindo em nova aba com rel seguro, sem botão nativo quando o navegador não suporta', () => {
    render(<ShareButtons url={URL_ART} title={TITULO} />);
    const wa = screen.getByRole('link', { name: 'Compartilhar no WhatsApp' });
    expect(wa).toHaveAttribute('target', '_blank');
    expect(wa).toHaveAttribute('rel', 'noopener noreferrer');
    expect(screen.queryByText('Compartilhar no celular')).toBeNull();
  });

  it('usa a folha de compartilhamento do celular quando existe', async () => {
    const share = jest.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'share', { value: share, configurable: true });
    render(<ShareButtons url={URL_ART} title={TITULO} text="Descrição" />);
    fireEvent.click(await screen.findByText('Compartilhar no celular'));
    expect(share).toHaveBeenCalledWith({ title: TITULO, text: 'Descrição', url: URL_ART });
  });

  it('não quebra se a pessoa fechar a folha de compartilhamento', async () => {
    Object.defineProperty(navigator, 'share', { value: jest.fn().mockRejectedValue(new Error('AbortError')), configurable: true });
    render(<ShareButtons url={URL_ART} title={TITULO} />);
    fireEvent.click(await screen.findByText('Compartilhar no celular'));
    await waitFor(() => expect(screen.getByText('Copiar link')).toBeInTheDocument());
  });

  it('copia o link e avisa', async () => {
    const writeText = jest.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true });
    render(<ShareButtons url={URL_ART} title={TITULO} />);
    fireEvent.click(screen.getByText('Copiar link'));
    expect(await screen.findByText('Link copiado!')).toBeInTheDocument();
    expect(writeText).toHaveBeenCalledWith(URL_ART);
  });
});
