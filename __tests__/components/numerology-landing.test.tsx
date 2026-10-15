import React from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { NumerologyLanding } from '@/components/numerology/landing';

const setup = (props = {}) => {
  const onGenerate = jest.fn();
  const onBack = jest.fn();
  render(<NumerologyLanding language="pt" loading={false} error="" onGenerate={onGenerate} onBack={onBack} {...props} />);
  return { onGenerate, onBack };
};

describe('NumerologyLanding', () => {
  it('apresenta a proposta, o que a pessoa recebe e um botão claro para gerar o mapa', async () => {
    const { onGenerate } = setup();
    expect(screen.getByRole('heading', { level: 1, name: /os números que regem a sua vida/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /seus números-chave/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /passado, presente e futuro/i })).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /gerar o meu mapa numerológico/i }));
    expect(onGenerate).toHaveBeenCalledTimes(1);
  });

  it('volta pelo botão e mostra o erro com a chance de tentar de novo', async () => {
    const { onBack, onGenerate } = setup({ error: 'Erro ao calcular mapa numerológico' });
    await userEvent.click(screen.getByRole('button', { name: /voltar/i }));
    expect(onBack).toHaveBeenCalled();
    expect(screen.getByRole('alert')).toHaveTextContent(/erro ao calcular/i);
    await userEvent.click(screen.getByRole('button', { name: /gerar o meu mapa numerológico/i }));
    expect(onGenerate).toHaveBeenCalled();
  });

  it('desabilita o botão enquanto calcula', () => {
    setup({ loading: true });
    expect(screen.getByRole('button', { name: /calculando o seu mapa/i })).toBeDisabled();
  });

  it('traduz para inglês', () => {
    setup({ language: 'en' });
    expect(screen.getByRole('button', { name: /generate my numerology map/i })).toBeInTheDocument();
  });
});
