'use client';

import React, { useEffect, useState } from 'react';
import { apiService } from '../services/api';
import '../styles/daily-guidance.css';

/** Chave para receber (ou parar de receber) o resumo da manhã por e-mail. Desligada por padrão. */
export const DailyEmailToggle: React.FC = () => {
  const [enabled, setEnabled] = useState<boolean | null>(null);
  const [saving, setSaving] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let alive = true;
    apiService
      .getDailyEmailPref()
      .then((r) => alive && setEnabled(r.enabled))
      .catch(() => alive && setEnabled(null)); // sem login ou sem rede: não mostra a opção
    return () => {
      alive = false;
    };
  }, []);

  if (enabled === null) return null;

  const toggle = async () => {
    const next = !enabled;
    setSaving(true);
    setFailed(false);
    try {
      const r = await apiService.setDailyEmailPref(next);
      setEnabled(r.enabled);
    } catch {
      setFailed(true); // mantém o estado anterior
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="dg-card dg-email">
      <div>
        <b id="dg-email-label">Resumo da manhã por e-mail</b>
        <p>Receba o clima e as ações do dia na sua caixa de entrada. Você pode desligar quando quiser.</p>
        {failed && <p role="alert" className="dg-email-error">Não foi possível salvar. Tente de novo.</p>}
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={enabled}
        aria-labelledby="dg-email-label"
        disabled={saving}
        className={`dg-switch${enabled ? ' dg-switch-on' : ''}`}
        onClick={toggle}
      >
        <span className="dg-switch-knob" />
      </button>
    </div>
  );
};
