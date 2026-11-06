'use client';

import React, { useEffect, useState } from 'react';
import { apiService } from '../services/api';
import type { GuidanceWeekDay } from '../services/api';
import { useDayKey } from '../hooks/useDayKey';
import {
  THEME_NAMES, attentionDays, bestDays, dayScore, parseISODate, toneOf, weekdayName, weekdayShort,
} from '../utils/guidance-week';
import '../styles/daily-guidance.css';

const TONE_LABEL = { good: 'Favorável', neutral: 'Neutro', bad: 'Cautela' } as const;
const dayNumber = (iso: string) => parseISODate(iso).getDate();

export const DailyGuidanceWeek: React.FC = () => {
  const [days, setDays] = useState<GuidanceWeekDay[] | null>(null);
  const dayKey = useDayKey();

  useEffect(() => {
    let alive = true;
    apiService
      .getDailyGuidanceWeek()
      .then((r) => alive && setDays(r.days))
      .catch(() => alive && setDays(null)); // sem mapa ou sem rede: não mostra a semana
    return () => {
      alive = false;
    };
  }, [dayKey]);

  if (!days || days.length === 0) return null;
  const best = bestDays(days);
  const attention = attentionDays(days);

  return (
    <section className="dg-wrap" aria-labelledby="dgw-title">
      <h3 id="dgw-title" className="dg-h">Sua semana</h3>
      <ul className="dg-days" aria-label="Clima dos próximos 7 dias">
        {days.map((d, i) => {
          const tone = toneOf(dayScore(d));
          return (
            <li key={d.date} className={`dg-d${i === 0 ? ' dg-d-on' : ''}`}
                aria-label={`${weekdayName(d.date)} ${dayNumber(d.date)}: ${TONE_LABEL[tone]}`}>
              <span>{weekdayShort(d.date)}</span>
              <b>{dayNumber(d.date)}</b>
              <i className={`dg-fill dg-${tone}`} style={{ width: 8, height: 8, borderRadius: '50%' }} />
            </li>
          );
        })}
      </ul>

      {best.length > 0 && (
        <div className="dg-card">
          <h4 className="dg-h">Melhores dias para…</h4>
          <ul className="dg-acts">
            {best.map(({ theme, day }) => (
              <li key={theme} className="dg-act dg-best">
                <span>{THEME_NAMES[theme]}</span>
                <span className="dg-pill dg-pill-good">{weekdayName(day.date)} {dayNumber(day.date)}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {attention.length > 0 && (
        <div className="dg-card">
          <h4 className="dg-h">Atenção</h4>
          <ul className="dg-acts">
            {attention.map(({ day, reasons }) => (
              <li key={day.date} className="dg-act dg-best">
                <span>{weekdayName(day.date)} {dayNumber(day.date)} · {reasons.join(' · ')}</span>
                <span className="dg-pill dg-pill-warn">Aviso</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
};
