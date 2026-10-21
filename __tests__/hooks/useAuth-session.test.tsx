import { renderHook, waitFor } from '@testing-library/react';
import { useAuth } from '@/hooks/useAuth';
import { apiService } from '@/services/api';

jest.mock('next/navigation', () => ({
  useRouter: () => ({ push: jest.fn(), replace: jest.fn() }),
}));

class FakeApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

jest.mock('@/services/api', () => ({
  AUTH_MODE: 'token',
  isAuthError: (e: any) => e?.status === 401 || e?.status === 403,
  apiService: {
    getCurrentUser: jest.fn(),
    getUserBirthChart: jest.fn(),
    logout: jest.fn(),
  },
}));

const api = apiService as jest.Mocked<typeof apiService>;

describe('useAuth: a sessão só cai quando o backend diz que ela não vale', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorage.clear();
    localStorage.setItem('auth_token', 'token-valido');
  });

  it('falha de rede ao abrir o app tenta de novo e mantém o login', async () => {
    (api.getCurrentUser as jest.Mock)
      .mockRejectedValueOnce(new Error('Failed to fetch'))
      .mockResolvedValueOnce({ email: 'ana@teste.com', name: 'Ana' });
    (api.getUserBirthChart as jest.Mock).mockResolvedValue(null);

    const { result } = renderHook(() => useAuth());

    await waitFor(() => expect(result.current.isCheckingAuth).toBe(false), { timeout: 4000 });
    expect(api.getCurrentUser).toHaveBeenCalledTimes(2);
    expect(api.logout).not.toHaveBeenCalled();
    expect(result.current.authData?.email).toBe('ana@teste.com');
  });

  it('servidor fora do ar em todas as tentativas não apaga o login', async () => {
    (api.getCurrentUser as jest.Mock).mockRejectedValue(new FakeApiError('Bad Gateway', 502));

    const { result } = renderHook(() => useAuth());

    await waitFor(() => expect(result.current.isCheckingAuth).toBe(false), { timeout: 6000 });
    expect(api.getCurrentUser).toHaveBeenCalledTimes(3);
    expect(api.logout).not.toHaveBeenCalled();
  }, 10000);

  it('401 apaga o login sem repetir', async () => {
    (api.getCurrentUser as jest.Mock).mockRejectedValue(new FakeApiError('Token inválido', 401));

    const { result } = renderHook(() => useAuth());

    await waitFor(() => expect(result.current.isCheckingAuth).toBe(false));
    expect(api.getCurrentUser).toHaveBeenCalledTimes(1);
    expect(api.logout).toHaveBeenCalled();
  });
});
