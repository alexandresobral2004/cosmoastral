import React from 'react';
import { render, screen, within } from '@testing-library/react';
import { LandingPageClient as HomePage } from '../../app/landing-client';

jest.mock('next/navigation', () => ({ useRouter: () => ({ push: jest.fn() }) }));

describe('landing page', () => {
  it('não mostra artigos do blog', () => {
    render(<HomePage sky={null} />);
    expect(screen.queryByText('Blog CosmoAstral')).not.toBeInTheDocument();
    expect(screen.queryByText('Ver todos os artigos')).not.toBeInTheDocument();
  });

  it('não mostra depoimentos enquanto não há autorização', () => {
    render(<HomePage sky={null} />);
    expect(screen.queryByText('Depoimentos Reais')).not.toBeInTheDocument();
    expect(screen.queryByText('Maria Silva')).not.toBeInTheDocument();
  });

  it('não mostra números de prova social sem verificação', () => {
    render(<HomePage sky={null} />);
    expect(screen.queryByText('+10.000')).not.toBeInTheDocument();
    expect(screen.queryByText('+50.000')).not.toBeInTheDocument();
    expect(screen.queryByText('98%')).not.toBeInTheDocument();
  });

  it('apresenta o que o sistema entrega', () => {
    const { container } = render(<HomePage sky={null} />);
    const secao = container.querySelector('.landing-sistema') as HTMLElement;
    expect(secao).not.toBeNull();
    expect(within(secao).getByText('O que você encontra no sistema')).toBeInTheDocument();
    expect(within(secao).getByText('Mapa astral')).toBeInTheDocument();
    expect(within(secao).getByText('Numerologia')).toBeInTheDocument();
  });

  it('mostra o passo a passo e rotula a demonstração como exemplo ilustrativo', () => {
    render(<HomePage sky={null} />);
    expect(screen.getByText('Como funciona')).toBeInTheDocument();
    expect(screen.getByText(/exemplo ilustrativo/i)).toBeInTheDocument();
  });

  it('tem um convite para o blog que leva a /blog, sem mostrar artigos', () => {
    const { container } = render(<HomePage sky={null} />);
    const convite = container.querySelector('.landing-blog-cta') as HTMLElement;
    expect(convite).not.toBeNull();
    expect(within(convite).getByText('Quer aprender astrologia com calma?')).toBeInTheDocument();
    expect(within(convite).getByRole('link', { name: 'Ler o blog' })).toHaveAttribute('href', '/blog');
  });

  it('não promete acesso ilimitado', () => {
    render(<HomePage sky={null} />);
    expect(screen.queryByText(/ilimitado/i)).not.toBeInTheDocument();
  });

  it('mostra a isca do céu de hoje quando há dado, com link para o céu completo', () => {
    const sky = {
      date: '2026-11-16',
      positions: [{ planet: 'Sol', sign: 'Escorpião', degree: 25, retrograde: false }],
      moon: { sign: 'Touro', phase: 'Lua Crescente' },
      void_of_course: { active: false, ends_at_utc: null },
      aspects: [{ a: 'Vênus', b: 'Marte', aspect: 'trígono', orb: 1 }],
      universal_day: 7,
      mercury_retrograde: false,
    };
    const { container } = render(<HomePage sky={sky} />);
    const isca = container.querySelector('.landing-ceu') as HTMLElement;
    expect(within(isca).getByText('Lua Crescente em Touro e Sol em Escorpião')).toBeInTheDocument();
    expect(within(isca).getByRole('link', { name: 'Ver o céu completo' })).toHaveAttribute('href', '/ceu-de-hoje');
  });
});
