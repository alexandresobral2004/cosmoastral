import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { PersonalDayCalculator } from '@/components/personal-day-calculator';
import { NUMERO_FAQ, PERSONAL_NUMBER } from '@/content/numero-do-dia';

const fill = (value: string) =>
  fireEvent.change(screen.getByLabelText('Data de nascimento'), { target: { value } });

describe('PersonalDayCalculator', () => {
  it('calcula dia, mês e ano pessoal (mesmos valores do backend)', () => {
    render(<PersonalDayCalculator today="2026-10-16" />);
    fill('1990-08-15');
    fireEvent.click(screen.getByRole('button', { name: 'Calcular' }));
    expect(screen.getByText(/Seu dia pessoal hoje: 5/)).toBeInTheDocument();
    expect(screen.getByText(/Seu mês pessoal: 7/)).toBeInTheDocument();
    expect(screen.getByText(/Seu ano pessoal: 6/)).toBeInTheDocument();
  });

  it('rejeita data vazia, inválida ou no futuro', () => {
    render(<PersonalDayCalculator today="2026-10-16" />);
    fireEvent.click(screen.getByRole('button', { name: 'Calcular' }));
    expect(screen.getByRole('alert')).toHaveTextContent('data de nascimento válida');
    fill('2030-01-01');
    fireEvent.click(screen.getByRole('button', { name: 'Calcular' }));
    expect(screen.getByRole('alert')).toBeInTheDocument();
    expect(screen.queryByText(/Seu dia pessoal hoje/)).toBeNull();
  });

  it('não envia a data para nenhuma API', () => {
    const spy = jest.spyOn(global, 'fetch' as never).mockImplementation((() => Promise.reject(new Error('não deveria chamar'))) as never);
    render(<PersonalDayCalculator today="2026-10-16" />);
    fill('1990-08-15');
    fireEvent.click(screen.getByRole('button', { name: 'Calcular' }));
    expect(spy).not.toHaveBeenCalled();
    spy.mockRestore();
  });
});

describe('conteúdo de numerologia', () => {
  it('tem significado para 1 a 9 e para os mestres', () => {
    for (const n of [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]) {
      expect(PERSONAL_NUMBER[n].tema).toBeTruthy();
      expect(PERSONAL_NUMBER[n].favorece.endsWith('.')).toBe(true);
    }
    NUMERO_FAQ.forEach((f) => expect(f.q.endsWith('?')).toBe(true));
  });
});
