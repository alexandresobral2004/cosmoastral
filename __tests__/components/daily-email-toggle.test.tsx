import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';

const getDailyEmailPref = jest.fn();
const setDailyEmailPref = jest.fn();
jest.mock('@/services/api', () => ({
  apiService: {
    getDailyEmailPref: (...a: unknown[]) => getDailyEmailPref(...a),
    setDailyEmailPref: (...a: unknown[]) => setDailyEmailPref(...a),
  },
}));
jest.mock('../../src/services/api', () => ({
  apiService: {
    getDailyEmailPref: (...a: unknown[]) => getDailyEmailPref(...a),
    setDailyEmailPref: (...a: unknown[]) => setDailyEmailPref(...a),
  },
}));

import { DailyEmailToggle } from '@/components/daily-email-toggle';

beforeEach(() => jest.clearAllMocks());

describe('DailyEmailToggle', () => {
  it('começa desligado e liga ao clicar', async () => {
    getDailyEmailPref.mockResolvedValue({ enabled: false });
    setDailyEmailPref.mockResolvedValue({ enabled: true });
    render(<DailyEmailToggle />);
    const sw = await screen.findByRole('switch', { name: /Resumo da manhã por e-mail/ });
    expect(sw).toHaveAttribute('aria-checked', 'false');
    fireEvent.click(sw);
    await waitFor(() => expect(setDailyEmailPref).toHaveBeenCalledWith(true));
    await waitFor(() => expect(sw).toHaveAttribute('aria-checked', 'true'));
  });

  it('desliga quando já estava ligado', async () => {
    getDailyEmailPref.mockResolvedValue({ enabled: true });
    setDailyEmailPref.mockResolvedValue({ enabled: false });
    render(<DailyEmailToggle />);
    const sw = await screen.findByRole('switch');
    fireEvent.click(sw);
    await waitFor(() => expect(setDailyEmailPref).toHaveBeenCalledWith(false));
    await waitFor(() => expect(sw).toHaveAttribute('aria-checked', 'false'));
  });

  it('mantém o estado e avisa quando salvar falha', async () => {
    getDailyEmailPref.mockResolvedValue({ enabled: false });
    setDailyEmailPref.mockRejectedValue(new Error('rede'));
    render(<DailyEmailToggle />);
    const sw = await screen.findByRole('switch');
    fireEvent.click(sw);
    expect(await screen.findByRole('alert')).toHaveTextContent('Não foi possível salvar');
    expect(sw).toHaveAttribute('aria-checked', 'false');
    expect(sw).not.toBeDisabled();
  });

  it('não aparece quando a API falha (sem login ou rede)', async () => {
    getDailyEmailPref.mockRejectedValue(new Error('401'));
    const { container } = render(<DailyEmailToggle />);
    await waitFor(() => expect(getDailyEmailPref).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });
});
