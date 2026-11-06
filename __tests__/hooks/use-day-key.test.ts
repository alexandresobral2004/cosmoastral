import { renderHook, act } from '@testing-library/react';
import { useDayKey } from '@/hooks/useDayKey';

const CINCO_MIN = 5 * 60 * 1000;

describe('useDayKey', () => {
  beforeEach(() => {
    jest.useFakeTimers();
    Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'visible' });
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('muda de valor ao virar meia-noite de Brasília', () => {
    jest.setSystemTime(new Date('2026-11-07T01:59:00Z')); // 22:59 de 6/11 em Brasília
    const { result } = renderHook(() => useDayKey());
    expect(result.current).toBe('2026-11-06');

    act(() => {
      jest.setSystemTime(new Date('2026-11-07T03:01:00Z')); // 00:01 de 7/11 em Brasília
      jest.advanceTimersByTime(CINCO_MIN);
    });
    expect(result.current).toBe('2026-11-07');
  });

  it('confere de novo ao voltar o foco para a aba', () => {
    jest.setSystemTime(new Date('2026-11-07T01:59:00Z'));
    const { result } = renderHook(() => useDayKey());

    act(() => {
      jest.setSystemTime(new Date('2026-11-07T03:01:00Z'));
      document.dispatchEvent(new Event('visibilitychange'));
    });
    expect(result.current).toBe('2026-11-07');
  });

  it('não re-renderiza quando o dia continua o mesmo', () => {
    jest.setSystemTime(new Date('2026-11-06T15:00:00Z'));
    const renders = jest.fn();
    renderHook(() => {
      renders();
      return useDayKey();
    });
    const antes = renders.mock.calls.length;

    act(() => {
      jest.setSystemTime(new Date('2026-11-06T16:00:00Z'));
      jest.advanceTimersByTime(CINCO_MIN);
      document.dispatchEvent(new Event('visibilitychange'));
    });
    expect(renders.mock.calls.length).toBe(antes);
  });
});
