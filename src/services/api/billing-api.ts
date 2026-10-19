import type { HttpClient } from './http-client';

export interface BillingPlan {
  id: string;
  nome: string;
  preco: number;
  geracoes_ia_mes: number;
  mensagens_chat_mes: number;
  recursos: string[];
}
export interface BillingPlans { planos: BillingPlan[]; pagamentos_ativos: boolean }
export interface BillingMe {
  plano: BillingPlan;
  /** false = plano gratuito sem premium: só a tela de Planos fica liberada */
  acesso: boolean;
  acesso_ate: string | null;
  assinatura: { plano: string; status: string; proximo_pagamento: string | null } | null;
}
/** `url` vem preenchida só no checkout do Mercado Pago (sem cartão); com cartão a assinatura é autorizada na hora. */
export interface CheckoutResult { url: string | null; assinatura_id: number; status: string; plano?: BillingPlan }

/** `reembolso` é true quando o cancelamento caiu nos 7 primeiros dias (acesso encerrado e reembolso a cargo do site). */
export interface CancelResult { plano: BillingPlan; reembolso: boolean }

export const createBillingApi = (http: HttpClient) => ({
  async getBillingPlans(): Promise<BillingPlans> {
    return await http.request('/api/billing/plans', { method: 'GET' });
  },

  async getBillingMe(): Promise<BillingMe> {
    return await http.request('/api/billing/me', { method: 'GET' });
  },

  async checkoutPlan(plan: string, cardTokenId?: string): Promise<CheckoutResult> {
    const body = cardTokenId ? { plan, card_token_id: cardTokenId } : { plan };
    return await http.request('/api/billing/checkout', { method: 'POST', body: JSON.stringify(body) }, 60000);
  },

  async cancelSubscription(): Promise<CancelResult> {
    return await http.request('/api/billing/cancel', { method: 'POST' });
  },
});
