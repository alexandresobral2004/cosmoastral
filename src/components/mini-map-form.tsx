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
      <div className="minimap-done" role="status">
        <p className="minimap-done-title">✦ Falta um passo: confirme seu e-mail.</p>
        <p>Enviamos um link para o e-mail informado (veja também o spam). Ao clicar nele, o seu mini mapa chega em seguida.</p>
      </div>
    );
  }

  return (
    <form className="minimap-form" onSubmit={onSubmit} noValidate={false}>
      <label>Nome{astral ? '' : ' completo de nascimento'}
        <input name="name" type="text" autoComplete="name" required minLength={2} maxLength={80} />
      </label>
      <label>E-mail
        <input name="email" type="email" autoComplete="email" required />
      </label>
      <label>Data de nascimento
        <input name="birth_date" type="date" required min="1900-01-01" max={new Date().toISOString().slice(0, 10)} />
      </label>
      {astral && (
        <>
          <label>Hora de nascimento <span className="minimap-hint">(opcional; sem ela não calculamos o Ascendente)</span>
            <input name="birth_time" type="time" />
          </label>
          <div className="minimap-place">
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
      <label>Verificação: quanto é {challenge ? `${challenge.a} ${challenge.op} ${challenge.b}` : '…'}?
        <input name="challenge" type="text" inputMode="numeric" pattern="-?[0-9]+" required autoComplete="off"
          value={answer} onChange={(e) => setAnswer(e.target.value)} disabled={!challenge} />
      </label>
      <label className="minimap-consent">
        <input name="consent" type="checkbox" />
        <span>Quero receber novidades e horóscopos da CosmoAstral por e-mail (opcional; você sai quando quiser).</span>
      </label>
      {error && <p className="minimap-error" role="alert">{error}</p>}
      <button type="submit" className="blog-cta minimap-submit" disabled={status === 'sending'}>
        {status === 'sending' ? 'Enviando…' : 'Receber meu mini mapa por e-mail'}
      </button>
      <p className="minimap-legal">Usamos seus dados só para calcular o mapa e enviá-lo. Veja a política de privacidade no rodapé do site.</p>
    </form>
  );
}
