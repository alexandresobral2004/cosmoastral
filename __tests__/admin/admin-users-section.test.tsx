import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AdminUsersSection } from '@/components/admin/admin-users-section';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: {
    listAdminUsers: jest.fn(),
    updateAdminUser: jest.fn(),
    deleteAdminUser: jest.fn(),
  },
}));

const user = (over: Record<string, unknown> = {}) => ({
  id: 7, email: 'ana@example.com', name: 'Ana Lima', is_active: true, email_verified: true,
  is_admin: false, admin_fixed: false, is_premium: false, created_at: '2026-10-01T12:00:00Z', ...over,
});
const list = (users: unknown[]) => ({ users, total: users.length, page: 1, page_size: 25 });
const api = apiService as unknown as Record<string, jest.Mock>;

describe('AdminUsersSection', () => {
  beforeEach(() => {
    jest.resetAllMocks();
    api.listAdminUsers.mockResolvedValue(list([user()]));
    api.updateAdminUser.mockResolvedValue(user());
    api.deleteAdminUser.mockResolvedValue(undefined);
  });

  it('lista os usuários e marca admin e premium', async () => {
    api.listAdminUsers.mockResolvedValue(list([user({ is_admin: true, is_premium: true }), user({ id: 8, email: 'b@example.com', name: null })]));
    const { container } = render(<AdminUsersSection />);
    expect(await screen.findByText('Ana Lima')).toBeInTheDocument();
    expect(container.querySelector('.adm-chip-admin')).toHaveTextContent('Admin');
    expect(container.querySelector('.adm-chip-premium')).toHaveTextContent('Premium');
    expect(screen.getByText('Sem nome')).toBeInTheDocument();
    expect(screen.getByText('2 usuários', { exact: false })).toBeInTheDocument();
  });

  it('tornar admin e tornar premium enviam o campo certo', async () => {
    render(<AdminUsersSection />);
    fireEvent.click(await screen.findByText('Tornar admin'));
    await waitFor(() => expect(api.updateAdminUser).toHaveBeenCalledWith(7, { is_admin: true }));
    fireEvent.click(screen.getByText('Tornar premium'));
    await waitFor(() => expect(api.updateAdminUser).toHaveBeenCalledWith(7, { is_premium: true }));
  });

  it('libera um plano acima da assinatura e mostra os dois', async () => {
    api.listAdminUsers.mockResolvedValue(list([user({ plan: 'mestre', plan_name: 'Mestre', plan_paid: 'essencial', plan_granted: 'mestre' })]));
    render(<AdminUsersSection />);
    expect(await screen.findByText(/assinatura: Essencial, liberado pelo admin: Mestre/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Plano liberado'), { target: { value: 'completo' } });
    await waitFor(() => expect(api.updateAdminUser).toHaveBeenCalledWith(7, { plan_granted: 'completo' }));
  });

  it('administrador já usa o Mestre: o seletor de plano fica travado', async () => {
    api.listAdminUsers.mockResolvedValue(list([user({ is_admin: true })]));
    render(<AdminUsersSection />);
    expect(await screen.findByLabelText('Plano liberado')).toBeDisabled();
  });

  it('admin fixo não pode ser rebaixado nem excluído pela tela', async () => {
    api.listAdminUsers.mockResolvedValue(list([user({ is_admin: true, admin_fixed: true })]));
    render(<AdminUsersSection />);
    expect(await screen.findByText('Admin fixo')).toBeInTheDocument();
    expect(screen.getByText('Remover admin')).toBeDisabled();
    expect(screen.getByText('Excluir')).toBeDisabled();
  });

  it('edita nome e e-mail e só manda o e-mail se mudou', async () => {
    render(<AdminUsersSection />);
    fireEvent.click(await screen.findByText('Editar'));
    fireEvent.change(screen.getByLabelText('Nome'), { target: { value: 'Ana Maria' } });
    fireEvent.click(screen.getByText('Salvar'));
    await waitFor(() => expect(api.updateAdminUser).toHaveBeenCalledWith(7, { name: 'Ana Maria', is_active: true }));

    fireEvent.click(await screen.findByText('Editar'));
    fireEvent.change(screen.getByLabelText('E-mail'), { target: { value: 'nova@example.com' } });
    fireEvent.click(screen.getByText('Salvar'));
    await waitFor(() => expect(api.updateAdminUser).toHaveBeenLastCalledWith(7, { name: 'Ana Lima', is_active: true, email: 'nova@example.com' }));
  });

  it('excluir pede confirmação antes de apagar', async () => {
    render(<AdminUsersSection />);
    fireEvent.click(await screen.findByText('Excluir'));
    expect(api.deleteAdminUser).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Cancelar'));
    expect(screen.queryByText('Sim, excluir')).toBeNull();
    fireEvent.click(screen.getByText('Excluir'));
    fireEvent.click(screen.getByText('Sim, excluir'));
    await waitFor(() => expect(api.deleteAdminUser).toHaveBeenCalledWith(7));
  });

  it('busca e filtro voltam para a página 1 e mostram o erro do servidor', async () => {
    render(<AdminUsersSection />);
    await screen.findByText('Ana Lima');
    fireEvent.change(screen.getByLabelText('Buscar usuários'), { target: { value: 'ana' } });
    fireEvent.click(screen.getByText('Buscar'));
    await waitFor(() => expect(api.listAdminUsers).toHaveBeenLastCalledWith({ search: 'ana', filter: '', page: 1, pageSize: 25 }));
    fireEvent.click(screen.getByRole('tab', { name: 'Premium' }));
    await waitFor(() => expect(api.listAdminUsers).toHaveBeenLastCalledWith({ search: 'ana', filter: 'premium', page: 1, pageSize: 25 }));

    api.updateAdminUser.mockRejectedValue(new Error('Este administrador é fixo.'));
    fireEvent.click(await screen.findByText('Tornar premium'));
    expect(await screen.findByText('Este administrador é fixo.')).toBeInTheDocument();
  });
});
