'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiService } from '@/services/api';
import type { AdminUser, AdminUserFilter, AdminUserPatch } from '@/services/api/admin-api';
import '@/styles/admin.css';

const PAGE_SIZE = 25;
const FILTERS: Array<{ id: AdminUserFilter; label: string }> = [
  { id: '', label: 'Todos' }, { id: 'admin', label: 'Administradores' }, { id: 'premium', label: 'Premium' }, { id: 'inativo', label: 'Inativos' },
];

const PLAN_NAMES: Record<string, string> = { free: 'Gratuito', essencial: 'Essencial', completo: 'Completo', mestre: 'Mestre' };

const dateBr = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString('pt-BR') : '—');
const dateTimeBr = (iso: string | null) =>
  iso ? new Date(iso).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }) : 'sem registro';

export const AdminUsersSection = () => {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState<AdminUserFilter>('');
  const [typed, setTyped] = useState('');
  const [search, setSearch] = useState('');
  const [editing, setEditing] = useState<AdminUser | null>(null);
  const [form, setForm] = useState({ name: '', email: '', is_active: true });
  const [confirmDelete, setConfirmDelete] = useState<number | null>(null);
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const data = await apiService.listAdminUsers({ search, filter, page, pageSize: PAGE_SIZE });
      setUsers(data.users);
      setTotal(data.total);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Não foi possível carregar os usuários.');
    }
  }, [search, filter, page]);

  useEffect(() => { void load(); }, [load]);

  const run = async (job: () => Promise<unknown>, ok: string) => {
    setBusy(true);
    try {
      await job();
      setMsg(ok);
      await load();
      return true;
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Falhou.');
      return false;
    } finally {
      setBusy(false);
    }
  };

  const patch = (u: AdminUser, change: AdminUserPatch, ok: string) => run(() => apiService.updateAdminUser(u.id, change), ok);

  const startEdit = (u: AdminUser) => {
    setEditing(u);
    setForm({ name: u.name ?? '', email: u.email, is_active: u.is_active });
    setConfirmDelete(null);
  };

  const saveEdit = async () => {
    if (!editing) return;
    const change: AdminUserPatch = { name: form.name, is_active: form.is_active };
    if (form.email.trim() !== editing.email) change.email = form.email.trim();
    if (await run(() => apiService.updateAdminUser(editing.id, change), 'Usuário atualizado.')) setEditing(null);
  };

  const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <section className="adm" aria-labelledby="adm-users-title">
      <header className="adm-head">
        <div>
          <h1 id="adm-users-title" className="adm-title">Usuários</h1>
          <p className="adm-sub">{total} {total === 1 ? 'usuário' : 'usuários'} · edite os dados, dê acesso de administrador ou marque como premium.</p>
        </div>
      </header>

      <form className="adm-toolbar" onSubmit={(e) => { e.preventDefault(); setPage(1); setSearch(typed); }}>
        <input className="adm-input" type="search" value={typed} onChange={(e) => setTyped(e.target.value)}
          placeholder="Buscar por nome ou e-mail" aria-label="Buscar usuários" />
        <button className="adm-btn adm-btn-primary" type="submit">Buscar</button>
      </form>
      <div role="tablist" className="adm-tabs">
        {FILTERS.map((f) => (
          <button key={f.id || 'todos'} role="tab" aria-selected={filter === f.id} className="adm-tab"
            onClick={() => { setFilter(f.id); setPage(1); }}>{f.label}</button>
        ))}
      </div>
      {msg && <p className="adm-note adm-note-status" role="status">{msg}</p>}

      <ul className="adm-list">
        {users.length === 0 && <li className="adm-empty">Nenhum usuário encontrado.</li>}
        {users.map((u) => (
          <li key={u.id} className="adm-user">
            <div className="adm-user-main">
              <strong className="adm-user-name">{u.name || 'Sem nome'}</strong>
              <span className="adm-user-email">{u.email}</span>
              <span className="adm-meta">Cadastro em {dateBr(u.created_at)} · Último login: {dateTimeBr(u.last_login_at)}</span>
              <span className="adm-meta">
                Plano {u.plan_name}
                {u.plan_granted ? ` (assinatura: ${PLAN_NAMES[u.plan_paid] ?? u.plan_paid}, liberado pelo admin: ${PLAN_NAMES[u.plan_granted] ?? u.plan_granted})` : ''} · IA no mês: {u.ia_mes}/{u.ia_limite} (total {u.ia_total})
                {u.chat_limite > 0 || u.chat_total > 0 ? ` · Chat no mês: ${u.chat_mes}/${u.chat_limite} (total ${u.chat_total})` : ''}
              </span>
              <span className="adm-chips">
                {u.is_admin && <span className="adm-chip adm-chip-admin">{u.admin_fixed ? 'Admin fixo' : 'Admin'}</span>}
                {u.is_premium && <span className="adm-chip adm-chip-premium">Premium</span>}
                {!u.is_active && <span className="adm-chip adm-chip-off">Inativo</span>}
                {!u.email_verified && <span className="adm-chip">E-mail não verificado</span>}
              </span>
            </div>
            <div className="adm-user-actions">
              <button className="adm-btn" disabled={busy || u.admin_fixed}
                title={u.admin_fixed ? 'Definido em ADMIN_EMAILS' : undefined}
                onClick={() => patch(u, { is_admin: !u.is_admin }, u.is_admin ? 'Acesso de administrador removido.' : 'Agora é administrador.')}>
                {u.is_admin ? 'Remover admin' : 'Tornar admin'}
              </button>
              <button className="adm-btn" disabled={busy}
                onClick={() => patch(u, { is_premium: !u.is_premium }, u.is_premium ? 'Premium removido.' : 'Agora é premium.')}>
                {u.is_premium ? 'Remover premium' : 'Tornar premium'}
              </button>
              <label className="adm-plan">
                <span>Plano liberado</span>
                <select className="adm-input" value={u.plan_granted ?? 'free'} disabled={busy || u.is_admin}
                  title={u.is_admin ? 'Administradores já usam o plano Mestre' : 'Vale só enquanto a pessoa tiver uma assinatura paga'}
                  onChange={(e) => patch(u, { plan_granted: e.target.value },
                    e.target.value === 'free' ? 'Plano liberado removido.' : `Plano ${PLAN_NAMES[e.target.value]} liberado.`)}>
                  <option value="free">Nenhum (vale a assinatura)</option>
                  <option value="essencial">Essencial</option>
                  <option value="completo">Completo</option>
                  <option value="mestre">Mestre</option>
                </select>
              </label>
              <button className="adm-btn" disabled={busy} onClick={() => startEdit(u)}>Editar</button>
              {confirmDelete === u.id ? (
                <span className="adm-confirm">
                  Excluir de vez?
                  <button className="adm-btn adm-btn-danger" disabled={busy}
                    onClick={async () => { if (await run(() => apiService.deleteAdminUser(u.id), 'Usuário excluído.')) setConfirmDelete(null); }}>Sim, excluir</button>
                  <button className="adm-btn" onClick={() => setConfirmDelete(null)}>Cancelar</button>
                </span>
              ) : (
                <button className="adm-btn adm-btn-danger" disabled={busy || u.admin_fixed} onClick={() => setConfirmDelete(u.id)}>Excluir</button>
              )}
            </div>

            {editing?.id === u.id && (
              <form className="adm-edit" onSubmit={(e) => { e.preventDefault(); void saveEdit(); }}>
                <label>Nome
                  <input className="adm-input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
                </label>
                <label>E-mail
                  <input className="adm-input" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
                </label>
                <label className="adm-check">
                  <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
                  Conta ativa (desmarque para impedir o login)
                </label>
                <div className="adm-actions">
                  <button className="adm-btn adm-btn-primary" type="submit" disabled={busy}>Salvar</button>
                  <button className="adm-btn" type="button" onClick={() => setEditing(null)}>Cancelar</button>
                </div>
              </form>
            )}
          </li>
        ))}
      </ul>

      {pages > 1 && (
        <nav className="adm-pager" aria-label="Paginação">
          <button className="adm-btn" disabled={page <= 1} onClick={() => setPage(page - 1)}>← Anterior</button>
          <span>Página {page} de {pages}</span>
          <button className="adm-btn" disabled={page >= pages} onClick={() => setPage(page + 1)}>Próxima →</button>
        </nav>
      )}
    </section>
  );
};
