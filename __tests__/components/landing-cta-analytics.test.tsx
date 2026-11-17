import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { LandingPage } from '@/components/landing-page';

jest.mock('@/lib/analytics', () => ({ track: jest.fn() }));

// Céu mínimo: o botão "Ver meu mapa" só aparece quando a isca do céu existe.
const SKY = {
  date: '2026-11-17',
  positions: [{ planet: 'Sol', sign: 'Escorpião', degree: 25, retrograde: false }],
  moon: { sign: 'Peixes', phase: 'Crescente' },
  void_of_course: { active: false, ends_at_utc: null },
  aspects: [],
  universal_day: 5,
  mercury_retrograde: false,
};

describe('landing: rastreio dos CTAs de entrada', () => {
  it('registra cta_entrar com o local do botão do cabeçalho e chama onEnter', () => {
    const { track } = jest.requireMock('@/lib/analytics');
    const onEnter = jest.fn();
    render(<LandingPage onEnter={onEnter} onGetStarted={jest.fn()} sky={SKY as never} />);

    fireEvent.click(screen.getByRole('button', { name: /^entrar$/i }));

    expect(track).toHaveBeenCalledWith('cta_entrar', { local: 'cabecalho' });
    expect(onEnter).toHaveBeenCalledTimes(1);
  });

  it('registra cta_entrar com o local do hero e chama onEnter', () => {
    const { track } = jest.requireMock('@/lib/analytics');
    const onEnter = jest.fn();
    render(<LandingPage onEnter={onEnter} onGetStarted={jest.fn()} sky={SKY as never} />);

    fireEvent.click(screen.getByText(/ver meu mapa/i));

    expect(track).toHaveBeenCalledWith('cta_entrar', { local: 'hero' });
    expect(onEnter).toHaveBeenCalledTimes(1);
  });
});
