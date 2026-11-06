import type { HttpClient } from './http-client';

export type GuidanceTheme = 'amor' | 'trabalho' | 'dinheiro' | 'emocao' | 'comunicacao' | 'energia';

export interface DailyGuidance {
  date: string;
  personal: { year: number; month: number; day: number; universal_day: number };
  sky: {
    moon_sign: string | null;
    moon_phase: string | null;
    void_of_course: { active: boolean; ends_at: string | null };
    mercury_retrograde: boolean;
  };
  themes: Record<GuidanceTheme, number>;
  labels: Record<GuidanceTheme, string>;
  convergences: Array<{ theme: GuidanceTheme; why: string }>;
  tensions: Array<{ theme: GuidanceTheme; why: string }>;
  texto: {
    clima: string;
    acoes: Array<{ tipo: 'fazer' | 'evitar'; texto: string }>;
    gerado_por: 'ia' | 'modelo';
  };
  helpful: boolean | null;
  dashboard: GuidanceDashboard;
}

/** Notas e rótulos do painel: energia e áreas de 0 a 10; Lua e planetas do próprio dia. */
export interface GuidanceDashboard {
  energy: { score: number; label: string };
  moon: {
    sign: string | null;
    phase: string | null;
    element: 'fogo' | 'terra' | 'ar' | 'agua' | null;
    ruler: string | null;
    element_themes: string[];
    void_of_course: { active: boolean; ends_at: string | null };
  };
  areas: Record<'amor' | 'carreira' | 'saude' | 'familia', { score: number; label: string }>;
  planets: Array<{ planet: string; sign: string; degree: number; retrograde: boolean }>;
}

export interface GuidanceWeekDay {
  date: string;
  personal_day: number;
  moon_sign?: string | null;
  moon_phase?: string | null;
  themes: Record<GuidanceTheme, number>;
  labels: Record<GuidanceTheme, string>;
  void_of_course: { active: boolean; ends_at: string | null };
  convergences: Array<{ theme: GuidanceTheme; why: string }>;
}

export const createDailyGuidanceApi = (http: HttpClient) => ({
  async getDailyGuidance(date?: string): Promise<DailyGuidance> {
    const query = date ? `?date=${encodeURIComponent(date)}` : '';
    return await http.request(`/api/daily-guidance${query}`, { method: 'GET' });
  },

  async getDailyGuidanceWeek(date?: string): Promise<{ days: GuidanceWeekDay[] }> {
    const query = date ? `?date=${encodeURIComponent(date)}` : '';
    return await http.request(`/api/daily-guidance/week${query}`, { method: 'GET' });
  },

  async getDailyGuidanceCalendar(days = 35): Promise<{ start: string; days: GuidanceWeekDay[] }> {
    return await http.request(`/api/daily-guidance/calendar?days=${days}`, { method: 'GET' });
  },

  async getDailyEmailPref(): Promise<{ enabled: boolean }> {
    return await http.request('/api/daily-guidance/email', { method: 'GET' });
  },

  async setDailyEmailPref(enabled: boolean): Promise<{ enabled: boolean }> {
    return await http.request('/api/daily-guidance/email', {
      method: 'PUT',
      body: JSON.stringify({ enabled }),
    });
  },

  async sendDailyGuidanceFeedback(date: string, helpful: boolean): Promise<{ ok: boolean }> {
    return await http.request('/api/daily-guidance/feedback', {
      method: 'POST',
      body: JSON.stringify({ date, helpful }),
    });
  },
});
