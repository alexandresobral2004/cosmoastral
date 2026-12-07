'use client';

import { FormEvent, useCallback, useEffect, useState } from 'react';
import { LocationAutocomplete } from './location-autocomplete';
import { track } from '@/lib/analytics';

export type MiniMapKind = 'astral' | 'numerology';

const API = process.env.NEXT_PUBLIC_API_URL || '';

interface Challenge { a: number; b: number; op: string; token: string }

const apiMessage = (data: unknown): string => {
  const detail = (data as { detail?: unknown })?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return String(detail[0].msg).replace(/^Value error, /, '');
  return 'Não foi possível enviar agora. Tente novamente em instantes.';
};

// Campos do formulário. O bloco [&_input] alcança o campo da cidade, que vem de LocationAutocomplete (sem className próprio).
const CAMPO = 'min-h-[46px] w-full rounded-xl border border-white/[.14] bg-white/[.08] px-3.5 text-base text-lua [font-family:inherit] [color-scheme:dark] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja';
const ROTULO = 'grid gap-1.5 font-semibold text-lilas-claro';
const DICA = 'font-normal text-[13px] text-lilas-suave';
const BOTAO = 'mx-auto mt-1 block w-fit min-h-12 cursor-pointer rounded-[14px] border-0 bg-laranja px-7 font-bold leading-12 text-roxo-noite [font-family:inherit] hover:brightness-[1.08] disabled:cursor-progress disabled:opacity-60';

/** Formulário público dos mini mapas do blog: o pedido gera um e-mail de confirmação; só depois do clique o mapa chega e vira lead. */
export function MiniMapForm({ kind, source }: { kind: MiniMapKind; source: string }) {
  const astral = kind === 'astral';
  const [place, setPlace] = useState('');
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null);
  const [status, setStatus] = useState<'idle' | 'sending' | 'done'>('idle');
  const [error, setError] = useState('');
  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [answer, setAnswer] = useState('');

  // Conta anti-robô: cada conta vale uma vez, então uma nova é pedida a cada tentativa recusada.
  const loadChallenge = useCallback(async () => {
    setAnswer('');
    try {
      const res = await fetch(`${API}/api/readings/challenge`);
      setChallenge(res.ok ? await res.json() : null);
    } catch {
      setChallenge(null);
    }
  }, []);
  useEffect(() => { loadChallenge(); }, [loadChallenge]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    if (astral && !coords) {
      setError('Escolha a cidade de nascimento na lista que aparece ao digitar.');
      return;
    }
    if (!challenge) {
      setError('Não conseguimos carregar a verificação. Atualize a página e tente de novo.');
      return;
    }
    const body: Record<string, unknown> = {
      challenge_token: challenge.token,
      challenge_answer: Number(answer),
      name: String(f.get('name') || ''),
      email: String(f.get('email') || ''),
      birth_date: String(f.get('birth_date') || ''),
      marketing_consent: f.get('consent') === 'on',
      source,
    };
    if (astral) {
      Object.assign(body, { birth_time: String(f.get('birth_time') || '') || null, latitude: coords!.lat,
        longitude: coords!.lon, birth_place: place });
    }
    setError('');
    setStatus('sending');
    try {
      const res = await fetch(`${API}/api/readings/${kind}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      });
      if (res.ok) { track('mini_mapa_enviado', { kind, source }); setStatus('done'); return; }
      setError(apiMessage(await res.json().catch(() => null)));
    } catch {
      setError('Sem conexão. Verifique a internet e tente novamente.');
    }
    setStatus('idle');
    loadChallenge();
  }

  if (status === 'done') {
    return (
      <div className="rounded-[18px] border border-laranja bg-white/[.06] px-[22px] py-7 text-center" role="status">
        <p className="mb-1.5 mt-0 text-2xl text-dourado-claro [font-family:var(--font-serif,Georgia,serif)]">✦ Falta um passo: confirme seu e-mail.</p>
        <p>Enviamos um link para o e-mail informado (veja também o spam). Ao clicar nele, o seu mini mapa chega em seguida.</p>
      </div>
    );
  }

  return (
    <form className="mt-2 grid gap-4 rounded-[18px] border border-white/[.14] bg-white/[.06] p-[22px]" onSubmit={onSubmit} noValidate={false}>
      <label className={ROTULO}>Nome{astral ? '' : ' completo de nascimento'}
        <input name="name" type="text" autoComplete="name" required minLength={2} maxLength={80} className={CAMPO} />
      </label>
      <label className={ROTULO}>E-mail
        <input name="email" type="email" autoComplete="email" required className={CAMPO} />
      </label>
      <label className={ROTULO}>Data de nascimento
        <input name="birth_date" type="date" required min="1900-01-01" max={new Date().toISOString().slice(0, 10)} className={CAMPO} />
      </label>
      {astral && (
        <>
          <label className={ROTULO}>Hora de nascimento <span className={DICA}>(opcional; sem ela não calculamos o Ascendente)</span>
            <input name="birth_time" type="time" className={CAMPO} />
          </label>
          <div className={`${ROTULO} [&>div]:w-full [&_div>div]:w-full [&_input]:min-h-[46px] [&_input]:w-full [&_input]:rounded-xl [&_input]:border [&_input]:border-white/[.14] [&_input]:bg-white/[.08] [&_input]:px-3.5 [&_input]:text-lua [&_input]:[font-family:inherit]`}>
            <span>Cidade de nascimento</span>
            <LocationAutocomplete
              placeholder="Digite a cidade"
              value={place}
              onChange={(v) => { setPlace(v); setCoords(null); }}
              onSelect={(s) => { setPlace(s.shortName); setCoords({ lat: s.lat, lon: s.lon }); }}
            />
          </div>
        </>
      )}
      <label className={ROTULO}>Verificação: quanto é {challenge ? `${challenge.a} ${challenge.op} ${challenge.b}` : '…'}?
        <input name="challenge" type="text" inputMode="numeric" pattern="-?[0-9]+" required autoComplete="off"
          value={answer} onChange={(e) => setAnswer(e.target.value)} disabled={!challenge} className={CAMPO} />
      </label>
      <label className="grid grid-cols-[auto_1fr] items-start gap-1.5 text-sm font-normal text-lilas-claro">
        <input name="consent" type="checkbox" className="mt-1 accent-laranja" />
        <span>Quero receber novidades e horóscopos da CosmoAstral por e-mail (opcional; você sai quando quiser).</span>
      </label>
      {error && <p className="m-0 text-sm text-[#FFB4A8]" role="alert">{error}</p>}
      <button type="submit" className={BOTAO} disabled={status === 'sending'}>
        {status === 'sending' ? 'Enviando…' : 'Receber meu mini mapa por e-mail'}
      </button>
      <p className="m-0 text-center text-xs text-lilas-suave">Usamos seus dados só para calcular o mapa e enviá-lo. Veja a política de privacidade no rodapé do site.</p>
    </form>
  );
}
