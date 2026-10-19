import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { SavedFooter } from '@/components/ui/saved-footer';

describe('SavedFooter', () => {
  it('mostra a data em que o texto foi guardado e atualiza ao clicar', () => {
    const onRefresh = jest.fn();
    render(<SavedFooter language="pt" savedAt="2026-10-18T12:00:00Z" onRefresh={onRefresh} />);
    expect(screen.getByText(/Salva em 18\/10\/2026/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Atualizar interpretação' }));
    expect(onRefresh).toHaveBeenCalledTimes(1);
  });

  it('sem data não mostra "Salva em" e desabilita o botão enquanto gera', () => {
    render(<SavedFooter language="pt" loading onRefresh={jest.fn()} />);
    expect(screen.queryByText(/Salva em/)).toBeNull();
    expect(screen.getByRole('button', { name: 'Atualizar interpretação' })).toBeDisabled();
  });

  it('fala inglês quando o idioma é en', () => {
    render(<SavedFooter language="en" savedAt="2026-10-18T12:00:00Z" onRefresh={jest.fn()} />);
    expect(screen.getByText(/Saved on/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Update interpretation' })).toBeInTheDocument();
  });
});
