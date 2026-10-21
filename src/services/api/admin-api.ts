import { API_BASE_URL, AUTH_MODE, type HttpClient } from './http-client';

export interface AdminUser {
  id: number;
  email: string;
  name: string | null;
  is_active: boolean;
  email_verified: boolean;
  is_admin: boolean;
  /** true = vem de ADMIN_EMAILS; não se rebaixa nem se exclui pela tela */
  admin_fixed: boolean;
  is_premium: boolean;
  created_at: string | null;
  /** data e hora do último login; null = sem login registrado (contas antigas ficam assim até o próximo login) */
  last_login_at: string | null;
  plan: string;
  plan_name: string;
  /** plano da assinatura (free, essencial, completo, mestre) */
  plan_paid: string;
  /** plano liberado pelo administrador; null = nenhum */
  plan_granted: string | null;
  /** interpretações novas de IA e mensagens de chat, no mês corrente e no total */
  ia_mes: number;
  ia_total: number;
  chat_mes: number;
  chat_total: number;
  ia_limite: number;
  chat_limite: number;
}

export interface AdminUserList { users: AdminUser[]; total: number; page: number; page_size: number }
export type AdminUserPatch = Partial<Pick<AdminUser, 'name' | 'email' | 'is_active' | 'is_admin' | 'is_premium'>> & {
  /** 'free' tira o plano liberado */
  plan_granted?: string;
};
export type AdminUserFilter = '' | 'admin' | 'premium' | 'inativo';

export interface AdminArticleRow { id: number; slug: string; kind: string; status: string; title: string; description: string; category: string; created_at: string | null }
export interface AdminArticleDetail extends AdminArticleRow {
  summary: string;
  sections: Array<{ titulo: string; paragrafos: string[]; lista?: string[] }>;
  origin: { veiculo: string; titulo: string; url: string } | null;
  review_notes: { jev?: string; inventa?: number; paragrafos_suspeitos?: string[] } | null;
}
export interface AdminBlogRun { started_at: string | null; trigger: string; created: number; discarded: Array<{ titulo: string; motivo: string }> }

export const createAdminApi = (http: HttpClient) => ({
  /** true só para administradores; a interface usa para mostrar o menu de administração. */
  async getAdminStatus(): Promise<boolean> {
    const res = await http.request<{ is_admin: boolean }>('/api/admin/status', { method: 'GET' });
    return res.is_admin === true;
  },

  // ----- Usuários -----
  listAdminUsers(params: { search?: string; filter?: AdminUserFilter; page?: number; pageSize?: number }): Promise<AdminUserList> {
    const q = new URLSearchParams();
    if (params.search?.trim()) q.set('search', params.search.trim());
    if (params.filter) q.set('filter', params.filter);
    q.set('page', String(params.page ?? 1));
    q.set('page_size', String(params.pageSize ?? 25));
    return http.request<AdminUserList>(`/api/admin/users?${q.toString()}`, { method: 'GET' });
  },
  updateAdminUser(id: number, patch: AdminUserPatch): Promise<AdminUser> {
    return http.request<AdminUser>(`/api/admin/users/${id}`, { method: 'PATCH', body: JSON.stringify(patch) });
  },
  async deleteAdminUser(id: number): Promise<void> {
    await http.request(`/api/admin/users/${id}`, { method: 'DELETE' });
  },

  // ----- Blog -----
  listAdminArticles(status: string): Promise<{ articles: AdminArticleRow[]; runs: AdminBlogRun[] }> {
    return http.request(`/api/admin/blog?status_filter=${encodeURIComponent(status)}`, { method: 'GET' });
  },
  getAdminArticle(id: number): Promise<AdminArticleDetail> {
    return http.request(`/api/admin/blog/${id}`, { method: 'GET' });
  },
  /** publish | unpublish | reject | regenerate-image | run (a rodada completa leva minutos) */
  async adminBlogAction(path: string): Promise<void> {
    await http.request(`/api/admin/blog${path}`, { method: 'POST' }, 240000);
  },
  /** Capa do rascunho (rota protegida): devolve uma URL local do arquivo, ou null se não houver capa. */
  async getAdminCoverUrl(id: number): Promise<string | null> {
    const token = http.getAuthToken();
    const res = await fetch(`${API_BASE_URL}/api/admin/blog/${id}/preview-image`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: AUTH_MODE === 'cookie' ? 'include' : undefined,
    });
    return res.ok ? URL.createObjectURL(await res.blob()) : null;
  },
});
