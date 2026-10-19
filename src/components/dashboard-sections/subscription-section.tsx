import React, { useCallback, useEffect, useRef, useState } from 'react';
import { UIIcons } from '../ui-icons';
import { apiService } from '../../services/api';
import type { BillingMe, BillingPlan } from '../../services/api';
import '../../styles/subscription-section.css';

const SDK_URL = 'https://sdk.mercadopago.com/js/v2';
const publicKey = () => process.env.NEXT_PUBLIC_MP_PUBLIC_KEY || '';

/** Só o que usamos do MercadoPago.js (campos seguros: o número do cartão nunca passa por este código). */
interface MpField { mount(id: string): void; unmount?: () => void }
interface MpInstance {
  fields: {
    create(type: 'cardNumber' | 'expirationDate' | 'securityCode', options: { placeholder: string }): MpField;
    createCardToken(data: { cardholderName: string; identificationType: string; identificationNumber: string }): Promise<{ id: string }>;
  };
}
declare global { interface Window { MercadoPago?: new (key: string, options: { locale: string }) => MpInstance } }

let sdkPromise: Promise<void> | null = null;
const loadSdk = (): Promise<void> => {
  if (typeof window === 'undefined') return Promise.reject(new Error('sem janela'));
  if (window.MercadoPago) return Promise.resolve();
  sdkPromise ??= new Promise<void>((resolve, reject) => {
    const script = document.createElement('script');
    script.src = SDK_URL;
    script.async = true;
    script.onload = () => resolve();
    script.onerror = () => { sdkPromise = null; reject(new Error('Não foi possível carregar o Mercado Pago.')); };
    document.head.appendChild(script);
  });
  return sdkPromise;
};

const brl = (value: number) => value.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const onlyDigits = (value: string) => value.replace(/\D/g, '');
const FALLBACK_ERROR = 'Não foi possível concluir o pagamento. Tente novamente.';
const MP_FIELD_ERRORS: Record<string, string> = {
  E301: 'Número do cartão inválido.',
  '205': 'Informe o número do cartão.',
  '208': 'Informe o mês de validade.',
  '209': 'Informe o ano de validade.',
  '212': 'Informe o tipo de documento.',
  '214': 'Informe o CPF do titular.',
  '221': 'Informe o nome do titular.',
  '224': 'Informe o código de segurança.',
  '325': 'Mês de validade inválido.',
  '326': 'Ano de validade inválido.',
};
const errorText = (e: unknown) => {
  if (e instanceof Error && e.message) return e.message;
  // MercadoPago.js rejeita com uma lista de { code, message }, não com Error
  const first = Array.isArray(e) ? e[0] : e;
  if (first && typeof first === 'object') {
    const { code, message } = first as { code?: unknown; message?: unknown };
    const known = MP_FIELD_ERRORS[String(code)];
    if (known) return known;
    if (typeof message === 'string' && message) return `Cartão recusado na conferência: ${message}`;
  }
  return FALLBACK_ERROR;
};

interface CardFormProps { plan: BillingPlan; onPaid: () => void; onCancel: () => void }

/** Cartão pago dentro do site: os campos são do Mercado Pago, que devolve só um token de uso único. */
const CardForm = ({ plan, onPaid, onCancel }: CardFormProps) => {
  const mpRef = useRef<MpInstance | null>(null);
  const [ready, setReady] = useState(false);
  const [name, setName] = useState('');
  const [cpf, setCpf] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let alive = true;
    const fields: MpField[] = [];
    loadSdk().then(() => {
      if (!alive || !window.MercadoPago) return;
      console.info('[assinatura] chave pública do Mercado Pago:', publicKey().split('-')[0] || 'AUSENTE (build sem NEXT_PUBLIC_MP_PUBLIC_KEY)');
      const mp = new window.MercadoPago(publicKey(), { locale: 'pt-BR' });
      mpRef.current = mp;
      const make = (type: 'cardNumber' | 'expirationDate' | 'securityCode', placeholder: string, id: string) => {
        const field = mp.fields.create(type, { placeholder });
        field.mount(id);
        fields.push(field);
      };
      make('cardNumber', 'Número do cartão', 'sub-card-number');
      make('expirationDate', 'MM/AA', 'sub-card-expiry');
      make('securityCode', 'CVV', 'sub-card-cvv');
      setReady(true);
    }).catch(e => alive && setError(errorText(e)));
    return () => { alive = false; fields.forEach(f => f.unmount?.()); };
  }, []);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    const cpfDigits = onlyDigits(cpf);
    if (!name.trim()) return setError('Informe o nome como está no cartão.');
    if (cpfDigits.length !== 11) return setError('Informe os 11 números do CPF do titular.');
    if (!mpRef.current) return setError('O formulário de cartão ainda está carregando.');
    setBusy(true);
    setError('');
    try {
      console.info('[assinatura] tokenizando o cartão no Mercado Pago', { plano: plan.id });
      const token = await mpRef.current.fields.createCardToken({
        cardholderName: name.trim(), identificationType: 'CPF', identificationNumber: cpfDigits,
      });
      console.info('[assinatura] cartão tokenizado; enviando a assinatura ao servidor', { plano: plan.id });
      await apiService.checkoutPlan(plan.id, token.id);
      console.info('[assinatura] assinatura confirmada pelo servidor', { plano: plan.id });
      onPaid();
    } catch (e) {
      console.error('[assinatura] falha ao assinar', { plano: plan.id, erro: e });
      setError(errorText(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="sub-form" onSubmit={submit} aria-label={`Pagamento do plano ${plan.nome}`}>
      <h3>Pagar o plano {plan.nome}: {brl(plan.preco)} por mês</h3>
      <p className="sub-note">Cobrança mensal no cartão de crédito. Os dados do cartão vão direto ao Mercado Pago e não ficam guardados aqui.</p>
      <div className="sub-field" id="sub-card-number" aria-label="Número do cartão" />
      <div className="sub-row">
        <div className="sub-field" id="sub-card-expiry" aria-label="Validade" />
        <div className="sub-field" id="sub-card-cvv" aria-label="Código de segurança" />
      </div>
      <label className="sub-label" htmlFor="sub-name">Nome como está no cartão</label>
      <input id="sub-name" className="sub-input" autoComplete="cc-name" value={name} onChange={e => setName(e.target.value)} />
      <label className="sub-label" htmlFor="sub-cpf">CPF do titular</label>
      <input id="sub-cpf" className="sub-input" inputMode="numeric" autoComplete="off" maxLength={14} value={cpf} onChange={e => setCpf(e.target.value)} />
      {error && <p className="sub-error" role="alert">{error}</p>}
      <div className="sub-actions">
        <button type="submit" className="sub-btn" disabled={busy || !ready}>{busy ? 'Processando…' : `Assinar por ${brl(plan.preco)}/mês`}</button>
        <button type="button" className="sub-link" onClick={onCancel} disabled={busy}>Voltar aos planos</button>
      </div>
    </form>
  );
};

/** Planos e assinatura. Com a chave pública do Mercado Pago o cartão é pago aqui; sem ela, abre o checkout deles. */
export const SubscriptionSection = ({ onBack }: { onBack: () => void }) => {
  const [plans, setPlans] = useState<BillingPlan[]>([]);
  const [active, setActive] = useState(true);
  const [me, setMe] = useState<BillingMe | null>(null);
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [choice, setChoice] = useState<BillingPlan | null>(null);
  const [paid, setPaid] = useState(false);
  const [error, setError] = useState('');
  const [redirecting, setRedirecting] = useState(false);
  const [confirmingCancel, setConfirmingCancel] = useState(false);
  const [cancelling, setCancelling] = useState(false);
  const [cancelled, setCancelled] = useState<boolean | null>(null); // true = cancelou nos 7 dias (reembolso)

  const load = useCallback(async () => {
    setStatus('loading');
    try {
      const [list, mine] = await Promise.all([apiService.getBillingPlans(), apiService.getBillingMe()]);
      setPlans(list.planos.filter(p => p.preco > 0));
      setActive(list.pagamentos_ativos);
      setMe(mine);
      setStatus('ready');
    } catch {
      setStatus('error');
    }
  }, []);
  useEffect(() => { void load(); }, [load]);

  const choose = async (plan: BillingPlan) => {
    setError('');
    if (publicKey()) return setChoice(plan);
    setRedirecting(true);
    try {
      const { url } = await apiService.checkoutPlan(plan.id);
      if (url) window.location.href = url;
      else setError('Não foi possível abrir o pagamento. Tente novamente.');
    } catch (e) {
      setError(errorText(e));
    } finally {
      setRedirecting(false);
    }
  };

  const cancel = async () => {
    setCancelling(true);
    setError('');
    try {
      const result = await apiService.cancelSubscription();
      setCancelled(result.reembolso);
      setConfirmingCancel(false);
      setMe(await apiService.getBillingMe());
    } catch (e) {
      setError(errorText(e));
    } finally {
      setCancelling(false);
    }
  };

  const header = (
    <div className="sub-header">
      <div>
        <h2 className="section-title">Planos e assinatura</h2>
        <p className="section-subtitle">Escolha o plano e pague com cartão de crédito, sem sair do CosmoAstrologia.</p>
      </div>
      <button type="button" onClick={onBack} className="section-back-button">
        <UIIcons.ArrowLeft size={18} />
        Voltar
      </button>
    </div>
  );

  if (status === 'loading') return <section className="sub">{header}<p className="sub-state" role="status">Carregando os planos…</p></section>;
  if (status === 'error') {
    return (
      <section className="sub">{header}
        <div className="sub-state"><p>Não foi possível carregar os planos agora.</p>
          <button type="button" className="sub-btn" onClick={() => void load()}>Tentar de novo</button></div>
      </section>
    );
  }
  if (paid) {
    return (
      <section className="sub">{header}
        <div className="sub-state" role="status">
          <h3>Assinatura confirmada</h3>
          <p>Seu plano {me?.plano.nome} já está liberado. A cobrança será feita todo mês no cartão informado.</p>
          <button type="button" className="sub-btn" onClick={onBack}>Continuar</button>
        </div>
      </section>
    );
  }
  if (choice) {
    return (
      <section className="sub">{header}
        <CardForm plan={choice} onCancel={() => setChoice(null)}
          onPaid={() => { setPaid(true); void apiService.getBillingMe().then(setMe).catch(() => undefined); }} />
      </section>
    );
  }

  const current = me?.plano.id ?? 'free';
  const hasSubscription = !!me?.assinatura && me.assinatura.status === 'authorized';
  return (
    <section className="sub">
      {header}
      <p className="sub-note">Seu plano atual: <strong>{me?.plano.nome}</strong>.</p>
      {me && me.acesso === false && <p className="sub-notice" role="status">Para usar o sistema, assine um dos planos abaixo.</p>}
      {!active && <p className="sub-error" role="alert">O pagamento está indisponível no momento. Tente mais tarde.</p>}
      {error && <p className="sub-error" role="alert">{error}</p>}
      <ul className="sub-plans">
        {plans.map(plan => (
          <li key={plan.id} className={`sub-plan${plan.id === current ? ' sub-plan-current' : ''}`}>
            <h3>{plan.nome}</h3>
            <p className="sub-price">{brl(plan.preco)}<span> por mês</span></p>
            <ul>{plan.recursos.map(r => <li key={r}>{r}</li>)}</ul>
            {plan.id === current
              ? <p className="sub-badge">Seu plano</p>
              : <button type="button" className="sub-btn" disabled={!active || redirecting || !!me?.assinatura} onClick={() => void choose(plan)}>Assinar {plan.nome}</button>}
          </li>
        ))}
      </ul>
      {me?.assinatura && <p className="sub-note">Você já tem uma assinatura. Para trocar de plano, cancele a atual primeiro.</p>}
      {cancelled !== null && (
        <p className="sub-note" role="status">
          {cancelled
            ? 'Assinatura cancelada. Como foi nos primeiros 7 dias, o acesso foi encerrado e o reembolso será feito para o seu cartão.'
            : 'Assinatura cancelada. Você não será mais cobrado e o plano segue até o fim do período já pago.'}
        </p>
      )}
      {hasSubscription && !confirmingCancel && (
        <button type="button" className="sub-link" onClick={() => setConfirmingCancel(true)}>Cancelar assinatura</button>
      )}
      {hasSubscription && confirmingCancel && (
        <div className="sub-state" role="alertdialog" aria-label="Cancelar assinatura">
          <h3>Cancelar a assinatura?</h3>
          <p>Nos 7 primeiros dias após a contratação, o acesso é encerrado na hora e o valor é reembolsado (o reembolso é feito manualmente pelo CosmoAstrologia).</p>
          <p>Depois dos 7 dias, não há reembolso e o plano continua até o fim do período já pago.</p>
          <div className="sub-actions">
            <button type="button" className="sub-btn" disabled={cancelling} onClick={() => void cancel()}>{cancelling ? 'Cancelando…' : 'Sim, cancelar assinatura'}</button>
            <button type="button" className="sub-link" disabled={cancelling} onClick={() => setConfirmingCancel(false)}>Manter minha assinatura</button>
          </div>
        </div>
      )}
    </section>
  );
};
