import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { LanguageProvider } from '@/i18n/language-provider';
import { WelcomeTour } from '@/components/welcome-tour';
import { WELCOME } from '@/content/welcome';

const renderTour = (hasAccess: boolean, onFinish = jest.fn()) => {
  render(<LanguageProvider><WelcomeTour hasAccess={hasAccess} onFinish={onFinish} /></LanguageProvider>);
  return onFinish;
};

const next = () => fireEvent.click(screen.getByRole('button', { name: 'Próximo' }));

describe('WelcomeTour', () => {
  it('começa na apresentação e avisa que o sistema não prevê o futuro', () => {
    renderTour(true);
    expect(screen.getByRole('heading', { name: 'Bem-vindo ao Cosmo Astral' })).toBeInTheDocument();
    expect(screen.getByText(/não preveem o futuro/)).toBeInTheDocument();
    expect(screen.getByText('Passo 1 de 5')).toBeInTheDocument();
  });

  it('explica os quatro mapas no segundo passo', () => {
    renderTour(true);
    next();
    for (const title of ['Mapa astral', 'Mapa numerológico', 'Revolução solar', 'Trânsitos astrológicos']) {
      expect(screen.getByRole('heading', { name: title })).toBeInTheDocument();
    }
  });

  it('percorre os cinco passos e volta com o botão Voltar', () => {
    renderTour(true);
    next(); next(); next();
    expect(screen.getByRole('heading', { name: 'Dicas para começar' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Voltar' }));
    expect(screen.getByRole('heading', { name: 'No seu dia a dia' })).toBeInTheDocument();
  });

  it('Pular fecha sem ir para Planos', () => {
    const onFinish = renderTour(false);
    fireEvent.click(screen.getByRole('button', { name: 'Pular' }));
    expect(onFinish).toHaveBeenCalledWith(false);
  });

  it('quem tem acesso termina em Começar, sem ir para Planos', () => {
    const onFinish = renderTour(true);
    next(); next(); next(); next();
    fireEvent.click(screen.getByRole('button', { name: 'Começar' }));
    expect(onFinish).toHaveBeenCalledWith(false);
  });

  it('quem não tem acesso termina em Ver os planos e é levado a Planos', () => {
    const onFinish = renderTour(false);
    next(); next(); next(); next();
    expect(screen.getByText(/escolha um plano/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Ver os planos' }));
    expect(onFinish).toHaveBeenCalledWith(true);
  });

  it('Esc e o botão Fechar encerram sem ir para Planos', () => {
    const onFinish = renderTour(false);
    fireEvent.keyDown(window, { key: 'Escape' });
    fireEvent.click(screen.getByRole('button', { name: 'Fechar' }));
    expect(onFinish).toHaveBeenCalledTimes(2);
    expect(onFinish).toHaveBeenCalledWith(false);
  });
});

describe('conteúdo de boas-vindas', () => {
  it('pt e en têm a mesma estrutura', () => {
    const shape = (c: typeof WELCOME.pt) => ({
      points: c.intro.points.length, maps: c.maps.items.length, situations: c.daily.situations.length, tips: c.tips.items.length,
    });
    expect(shape(WELCOME.en)).toEqual(shape(WELCOME.pt));
  });

  it('não usa cerquilhas nos textos', () => {
    expect(JSON.stringify(WELCOME.pt)).not.toContain('#');
    expect(JSON.stringify(WELCOME.en)).not.toContain('#');
  });
});
