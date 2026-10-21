'use client';

import React from 'react';
import { AstroInput } from './astro-input';
import { UIIcons } from './ui-icons';
import { useLanguage } from '../i18n';
import '../styles/login-page.css';

/** Hora usada quando a pessoa não sabe a hora do nascimento: o meio do dia erra menos o ascendente. */
export const UNKNOWN_BIRTH_TIME = '12:00';

interface BirthTimeFieldProps {
  value: string;
  onChange: (value: string) => void;
  /** A pessoa marcou "não sei a hora" (a hora fica 12:00 e o ascendente é aproximado). */
  unknown: boolean;
  onUnknownChange: (unknown: boolean) => void;
  label?: string;
  error?: string;
  autoFocus?: boolean;
}

/**
 * Hora de nascimento com o seletor nativo (roda de hora no iOS, relógio no Android),
 * mais a opção "não sei a hora", que preenche 12:00 e avisa que o ascendente fica aproximado.
 */
export const BirthTimeField = ({
  value,
  onChange,
  unknown,
  onUnknownChange,
  label,
  error,
  autoFocus,
}: BirthTimeFieldProps) => {
  const { language } = useLanguage();
  const pt = language === 'pt';

  const toggleUnknown = () => {
    const next = !unknown;
    onUnknownChange(next);
    onChange(next ? UNKNOWN_BIRTH_TIME : '');
  };

  return (
    <div className="birth-time-field">
      <AstroInput
        label={label ?? (pt ? 'Hora de Nascimento' : 'Birth Time')}
        type="time"
        step={60}
        value={value}
        onChange={(e) => {
          onUnknownChange(false);
          onChange(e.target.value.slice(0, 5));
        }}
        disabled={unknown}
        error={error}
        autoFocus={autoFocus}
      />
      <label className="birth-time-unknown">
        <input type="checkbox" checked={unknown} onChange={toggleUnknown} />
        <span>{pt ? 'Não sei a hora exata' : "I don't know the exact time"}</span>
      </label>
      {unknown && (
        <p className="birth-time-note">
          <UIIcons.Info size={12} />
          <span>
            {pt
              ? 'Usaremos 12:00. Sol, Lua e planetas saem certos; o ascendente fica aproximado.'
              : "We'll use 12:00. Sun, Moon and planets are accurate; the ascendant is approximate."}
          </span>
        </p>
      )}
    </div>
  );
};
