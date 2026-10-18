import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SubscriptionSection } from '@/components/dashboard-sections/subscription-section';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getBillingPlans: jest.fn(), getBillingMe: jest.fn(), checkoutPlan: jest.fn(), cancelSubscription: jest.fn() },
}));

type Api = Record<'getBillingPlans' | 'getBillingMe' | 'checkoutPlan' | 'cancelSubscription', jest.Mock>;

const plano = (id: string, nome: string, preco: number) => ({ id, nome, preco, geracoes_ia_mes: 10, mensagens_chat_mes: 0, recursos: [`Recurso do ${nome}`] });
const plans = { pagamentos_ativos: true, planos: [plano('free', 'Gratuito', 0), plano('essencial', 'Essencial', 14.9), plano('mestre', 'Mestre', 59.9)] };
const me = (id = 'free', nome = 'Gratuito', assinatura: unknown = null) => ({ plano: plano(id, nome, 0), acesso_ate: null, assinatura });

const createCardToken = jest.fn();
const mounted: string[] = [];
class FakeMercadoPago {
  fields = {
    create: () => ({ mount: (id: string) => { mounted.push(id); } }),
    createCardToken,
  };
}

/** Cada teste decide se a chave pública do Mercado Pago existe (sem ela a tela usa o checkout deles). */
const open = (publicKey: string, current: ReturnType<typeof me> = me()) => {
  process.env.NEXT_PUBLIC_MP_PUBLIC_KEY = publicKey;
  const api = apiService as unknown as Api;
  api.getBillingPlans.mockResolvedValue(plans);
  api.getBillingMe.mockResolvedValue(current);
  render(<SubscriptionSection onBack={() => {}} />);
  return api;
};

beforeEach(() => {
  jest.resetAllMocks();
  mounted.length = 0;
  (window as unknown as { MercadoPago: unknown }).MercadoPago = FakeMercadoPago;
});
afterAll(() => { delete process.env.NEXT_PUBLIC_MP_PUBLIC_KEY; });

it('mostra só os planos pagos, com preço e recursos, e marca o plano atual', async () => {
  open('TEST-pk');
  expect(await screen.findByRole('heading', { name: 'Mestre' })).toBeInTheDocument();
  expect(screen.queryByRole('heading', { name: 'Gratuito' })).not.toBeInTheDocument();
  expect(screen.getByText(/R\$\s*59,90/)).toBeInTheDocument();
  expect(screen.getByText('Recurso do Essencial')).toBeInTheDocument();
  expect(screen.getByText(/Seu plano atual:/)).toHaveTextContent('Gratuito');
});

it('paga com cartão dentro do site: tokeniza, envia só o token e confirma a assinatura', async () => {
  const api = open('TEST-pk');
  createCardToken.mockResolvedValue({ id: 'tok-1' });
  api.checkoutPlan.mockResolvedValue({ url: null, assinatura_id: 1, status: 'authorized' });

  await userEvent.click(await screen.findByRole('button', { name: 'Assinar Mestre' }));
  await waitFor(() => expect(mounted).toEqual(['sub-card-number', 'sub-card-expiry', 'sub-card-cvv']));
  await userEvent.type(screen.getByLabelText('Nome como está no cartão'), 'Maria da Silva');
  await userEvent.type(screen.getByLabelText('CPF do titular'), '123.456.789-09');
  await userEvent.click(screen.getByRole('button', { name: /Assinar por/ }));

  expect(createCardToken).toHaveBeenCalledWith({ cardholderName: 'Maria da Silva', identificationType: 'CPF', identificationNumber: '12345678909' });
  expect(api.checkoutPlan).toHaveBeenCalledWith('mestre', 'tok-1');
  expect(await screen.findByText('Assinatura confirmada')).toBeInTheDocument();
});

it('CPF incompleto não chama o Mercado Pago nem o backend', async () => {
  const api = open('TEST-pk');
  await userEvent.click(await screen.findByRole('button', { name: 'Assinar Essencial' }));
  await waitFor(() => expect(mounted).toHaveLength(3));
  await userEvent.type(screen.getByLabelText('Nome como está no cartão'), 'Maria');
  await userEvent.type(screen.getByLabelText('CPF do titular'), '123');
  await userEvent.click(screen.getByRole('button', { name: /Assinar por/ }));

  expect(await screen.findByRole('alert')).toHaveTextContent('11 números do CPF');
  expect(createCardToken).not.toHaveBeenCalled();
  expect(api.checkoutPlan).not.toHaveBeenCalled();
});

it('cartão recusado mostra a mensagem do servidor e deixa tentar de novo', async () => {
  const api = open('TEST-pk');
  createCardToken.mockResolvedValue({ id: 'tok-2' });
  api.checkoutPlan.mockRejectedValue(new Error('O cartão não foi aprovado. Confira os dados ou tente outro cartão.'));

  await userEvent.click(await screen.findByRole('button', { name: 'Assinar Mestre' }));
  await waitFor(() => expect(mounted).toHaveLength(3));
  await userEvent.type(screen.getByLabelText('Nome como está no cartão'), 'Maria');
  await userEvent.type(screen.getByLabelText('CPF do titular'), '12345678909');
  await userEvent.click(screen.getByRole('button', { name: /Assinar por/ }));

  expect(await screen.findByRole('alert')).toHaveTextContent('O cartão não foi aprovado');
  expect(screen.getByRole('button', { name: /Assinar por/ })).toBeEnabled();
});

it('sem chave pública usa o checkout do Mercado Pago como plano B', async () => {
  const api = open('');
  api.checkoutPlan.mockResolvedValue({ url: null, assinatura_id: 1, status: 'pending' });

  await userEvent.click(await screen.findByRole('button', { name: 'Assinar Essencial' }));

  expect(api.checkoutPlan).toHaveBeenCalledWith('essencial');
  expect(await screen.findByRole('alert')).toHaveTextContent('Não foi possível abrir o pagamento');
  expect(mounted).toHaveLength(0);
});

it('quem já tem assinatura não vê botões de assinar outro plano', async () => {
  open('TEST-pk', me('essencial', 'Essencial', { plano: 'essencial', status: 'authorized', proximo_pagamento: null }));
  expect(await screen.findByText('Seu plano')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Assinar Mestre' })).toBeDisabled();
  expect(screen.getByText(/cancele a atual primeiro/)).toBeInTheDocument();
});

it('cancelar pede confirmação com o aviso dos 7 dias e só então cancela', async () => {
  const api = open('TEST-pk', me('essencial', 'Essencial', { plano: 'essencial', status: 'authorized', proximo_pagamento: null }));
  api.cancelSubscription.mockResolvedValue({ plano: plano('free', 'Gratuito', 0), reembolso: false });

  await userEvent.click(await screen.findByRole('button', { name: 'Cancelar assinatura' }));
  expect(screen.getByText(/Nos 7 primeiros dias/)).toBeInTheDocument();
  expect(api.cancelSubscription).not.toHaveBeenCalled();
  await userEvent.click(screen.getByRole('button', { name: 'Sim, cancelar assinatura' }));

  expect(api.cancelSubscription).toHaveBeenCalledTimes(1);
  expect(await screen.findByText(/não será mais cobrado/)).toBeInTheDocument();
});

it('cancelar dentro dos 7 dias avisa do reembolso e "Manter" desiste sem cancelar', async () => {
  const api = open('TEST-pk', me('essencial', 'Essencial', { plano: 'essencial', status: 'authorized', proximo_pagamento: null }));
  api.cancelSubscription.mockResolvedValue({ plano: plano('free', 'Gratuito', 0), reembolso: true });

  await userEvent.click(await screen.findByRole('button', { name: 'Cancelar assinatura' }));
  await userEvent.click(screen.getByRole('button', { name: 'Manter minha assinatura' }));
  expect(api.cancelSubscription).not.toHaveBeenCalled();

  await userEvent.click(screen.getByRole('button', { name: 'Cancelar assinatura' }));
  await userEvent.click(screen.getByRole('button', { name: 'Sim, cancelar assinatura' }));
  expect(await screen.findByText(/o reembolso será feito/)).toBeInTheDocument();
});
