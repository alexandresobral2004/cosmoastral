'use client';

import React, { useState } from 'react';
import { PERIOD_HELP, PERSONAL_NUMBER } from '../content/numero-do-dia';
import { parseYMD, personalDay, personalMonth, personalYear, type Cycle } from '../utils/numerology-cycles';

interface Props {
  /** Data de hoje (AAAA-MM-DD) vinda do servidor, para o resultado não variar entre servidor e navegador. */
  today: string;
}

interface Result { year: Cycle; month: Cycle; day: Cycle }

const Card: React.FC<{ title: string; cycle: Cycle; help: string }> = ({ title, cycle, help }) => {
  const m = PERSONAL_NUMBER[cycle.number];
  return (
    <div className="ceu-box pdc-card">
      <h3>{title}: {cycle.number}{cycle.isMaster ? ` (mestre, reduz a ${cycle.reduced})` : ''}</h3>
      <p><b>{m.tema}.</b> Favorece {m.favorece} Atenção a {m.cautela}</p>
      <p className="pdc-help">{help}</p>
    </div>
  );
};

export const PersonalDayCalculator: React.FC<Props> = ({ today }) => {
  const [birth, setBirth] = useState('');
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState('');

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const b = parseYMD(birth);
    const t = parseYMD(today);
    if (!b || !t || b.year < 1900 || birth > today) {
      setResult(null);
      setError('Informe uma data de nascimento válida.');
      return;
    }
    setError('');
    setResult({ year: personalYear(b, t.year), month: personalMonth(b, t.year, t.month), day: personalDay(b, t) });
  };

  return (
    <section aria-labelledby="h-calc" className="pdc">
      <h2 id="h-calc">Calcule o seu dia pessoal</h2>
      <form onSubmit={submit} className="pdc-form" noValidate>
        <label htmlFor="pdc-birth">Data de nascimento</label>
        <input id="pdc-birth" type="date" value={birth} max={today} min="1900-01-01"
               onChange={(e) => setBirth(e.target.value)} aria-invalid={!!error}
               aria-describedby={error ? 'pdc-error' : undefined} />
        <button type="submit" className="ceu-cta">Calcular</button>
      </form>
      {error && <p id="pdc-error" role="alert" className="pdc-error">{error}</p>}
      {result && (
        <div aria-live="polite">
          <Card title="Seu dia pessoal hoje" cycle={result.day} help={PERIOD_HELP.day} />
          <Card title="Seu mês pessoal" cycle={result.month} help={PERIOD_HELP.month} />
          <Card title="Seu ano pessoal" cycle={result.year} help={PERIOD_HELP.year} />
        </div>
      )}
    </section>
  );
};
