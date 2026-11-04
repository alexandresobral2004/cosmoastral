import React from 'react';
import { render } from '@testing-library/react';
import DashboardPage from '../../app/dashboard/page';
import { useAuth } from '@/hooks/useAuth';

const push = jest.fn();
jest.mock('next/navigation', () => ({ useRouter: () => ({ push }) }));
jest.mock('@/hooks/useAuth', () => ({ useAuth: jest.fn() }));
jest.mock('@/components/cosmos-dashboard', () => ({ CosmosDashboard: () => <div>painel</div> }));

const auth = (over = {}) => ({
  userData: null, isCheckingAuth: false, needsBirthData: false,
  handleViewInterpretation: jest.fn(), handleLogout: jest.fn(), setUserData: jest.fn(), ...over,
});

beforeEach(() => { push.mockReset(); });

it('quem está logado mas sem dados de nascimento vai para o cadastro, não para o login', () => {
  (useAuth as jest.Mock).mockReturnValue(auth({ needsBirthData: true }));
  render(<DashboardPage />);
  expect(push).toHaveBeenCalledWith('/onboarding/google');
});

it('quem não está logado vai para o login', () => {
  (useAuth as jest.Mock).mockReturnValue(auth());
  render(<DashboardPage />);
  expect(push).toHaveBeenCalledWith('/login');
});

it('quem saiu do sistema (ou teve a sessão encerrada) vai para a landing, não para o login', () => {
  (useAuth as jest.Mock).mockReturnValue(auth({ sessaoEncerrada: true }));
  render(<DashboardPage />);
  expect(push).toHaveBeenCalledWith('/');
  expect(push).not.toHaveBeenCalledWith('/login');
});

it('com os dados cadastrados abre o painel e não redireciona', () => {
  (useAuth as jest.Mock).mockReturnValue(auth({ userData: { name: 'Ana' } }));
  const { getByText } = render(<DashboardPage />);
  expect(getByText('painel')).toBeInTheDocument();
  expect(push).not.toHaveBeenCalled();
});

it('enquanto verifica a sessão não redireciona', () => {
  (useAuth as jest.Mock).mockReturnValue(auth({ isCheckingAuth: true }));
  render(<DashboardPage />);
  expect(push).not.toHaveBeenCalled();
});
