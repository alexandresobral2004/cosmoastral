import { ApiError, isAuthError, type HttpClient } from './http-client';
import type { AuthToken, BirthChartResponse, BirthChartWheelData, BirthData, UserRegisterData } from './types';

export const createAuthApi = (http: HttpClient) => ({
  async registerUser(data: UserRegisterData): Promise<AuthToken | { message: string; requires_verification: boolean; email: string }> {
    // Timeout maior para registro (60s) pois inclui cálculo do mapa astral
    const response = await http.request<AuthToken | { message: string; requires_verification: boolean; email: string }>(
      '/api/auth/register',
      {
        method: 'POST',
        body: JSON.stringify(data),
      },
      60000 // 60 segundos de timeout
    );

    // Se retornou token, salvar (caso não precise verificação)
    if (response && 'access_token' in response && response.access_token) {
      http.storeToken(response.access_token);
    }

    return response;
  },

  async verifyEmail(email: string, code: string): Promise<AuthToken> {
    const response = await http.request<AuthToken>('/api/auth/verify-email', {
      method: 'POST',
      body: JSON.stringify({ email, code }),
    });

    // Salvar token após verificação
    if (response.access_token) {
      http.storeToken(response.access_token);
    }

    return response;
  },

  async resendVerificationCode(email: string): Promise<void> {
    await http.request('/api/auth/resend-verification', {
      method: 'POST',
      body: JSON.stringify({ email }),
    });
  },

  async loginUser(email: string, password: string): Promise<AuthToken> {
    const response = await http.request<AuthToken>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    // Salvar token
    if (response.access_token) {
      http.storeToken(response.access_token);
    }

    return response;
  },

  async getCurrentUser(): Promise<any> {
    if (!http.hasCredentials()) {
      return null;
    }

    try {
      return await http.request<any>('/api/auth/me');
    } catch (error) {
      // Só "sessão inválida" vira null; falha de rede ou do servidor sobe, para não deslogar à toa
      if (isAuthError(error)) return null;
      throw error;
    }
  },

  /** Registra que o usuário viu a tela de boas-vindas. */
  async markWelcomeSeen(): Promise<void> {
    await http.request('/api/auth/welcome-seen', { method: 'POST' });
  },

  async getUserBirthChart(): Promise<BirthChartResponse | null> {
    if (!http.hasCredentials()) {
      return null;
    }

    try {
      return await http.request<BirthChartResponse>('/api/auth/birth-chart');
    } catch (error) {
      // 404 = ainda sem mapa; qualquer outra falha sobe, para não mandar a pessoa ao cadastro do mapa
      if (error instanceof ApiError && error.status === 404) return null;
      if (isAuthError(error)) return null;
      throw error;
    }
  },

  async getBirthChartWheel(): Promise<BirthChartWheelData | null> {
    if (!http.hasCredentials()) {
      return null;
    }

    try {
      return await http.request<BirthChartWheelData>('/api/auth/birth-chart/wheel');
    } catch {
      return null;
    }
  },

  async updateUser(data: {
    name?: string;
    email?: string;
    password?: string;
    birth_data?: BirthData;
  }): Promise<void> {
    await http.request('/api/auth/me', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  logout() {
    http.clearToken();
    // Apaga também o cookie httpOnly (melhor esforço; não bloqueia a saída)
    if (typeof window !== 'undefined') {
      void http.request('/api/auth/logout', { method: 'POST' }).catch(() => undefined);
    }
  },

  // ===== AUTENTICAÇÃO GOOGLE =====

  async verifyGoogleToken(credential: string): Promise<{
    email: string;
    name: string;
    picture?: string;
    google_id: string;
  }> {
    const response = await http.request<{
      email: string;
      name: string;
      picture?: string;
      google_id: string;
    }>('/api/auth/google/verify', {
      method: 'POST',
      body: JSON.stringify({ credential }),
    });

    return response;
  },

  /** Envia só a credencial do Google; o backend a valida e devolve quem é o usuário. */
  async googleAuth(credential: string): Promise<{
    access_token: string;
    token_type: string;
    is_new_user: boolean;
    needs_onboarding: boolean;
    email: string;
    name: string;
  }> {
    const response = await http.request<{
      access_token: string;
      token_type: string;
      is_new_user: boolean;
      needs_onboarding: boolean;
      email: string;
      name: string;
    }>('/api/auth/google', {
      method: 'POST',
      body: JSON.stringify({ credential }),
    });

    // Salvar token
    if (response.access_token) {
      http.storeToken(response.access_token);
    }

    return response;
  },

  async completeOnboarding(data: {
    name: string;
    birth_date: string; // ISO format
    birth_time: string; // HH:MM
    birth_place: string;
    latitude: number;
    longitude: number;
  }): Promise<BirthChartResponse> {
    return await http.request<BirthChartResponse>('/api/auth/complete-onboarding', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // RAG - Interpretação Astrológica,
});
