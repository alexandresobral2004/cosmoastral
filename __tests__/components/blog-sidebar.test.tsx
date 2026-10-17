import { render, screen } from '@testing-library/react';
import { BlogSidebar } from '@/components/blog-sidebar';

describe('BlogSidebar', () => {
  it('tem Home, Mapa Astral, Horóscopo (Diário, Semanal, Mensal) e Mapa Numerológico', () => {
    render(<BlogSidebar />);
    expect(screen.getByRole('link', { name: /Home/ })).toHaveAttribute('href', '/blog');
    expect(screen.getByRole('link', { name: /Mapa Astral/ })).toHaveAttribute('href', '/blog/mapa-astral-gratis');
    expect(screen.getByRole('link', { name: /Mapa Numerológico/ })).toHaveAttribute('href', '/blog/numerologia-gratis');
    expect(screen.getByRole('link', { name: 'Diário' })).toHaveAttribute('href', '/blog/horoscopo/diario');
    expect(screen.getByRole('link', { name: 'Semanal' })).toHaveAttribute('href', '/blog/horoscopo/semanal');
    expect(screen.getByRole('link', { name: 'Mensal' })).toHaveAttribute('href', '/blog/horoscopo/mensal');
  });

  it('abre o submenu do horóscopo quando a página é de horóscopo', () => {
    const { container } = render(<BlogSidebar horoscopoAberto />);
    expect(container.querySelector('details')?.hasAttribute('open')).toBe(true);
  });
});
