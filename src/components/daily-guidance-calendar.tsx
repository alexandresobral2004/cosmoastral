'use client';

import React, { useEffect, useMemo, useState } from 'react';
import { apiService } from '../services/api';
import type { GuidanceTheme, GuidanceWeekDay } from '../services/api';
import { useDayKey } from '../hooks/useDayKey';
import { THEME_NAMES, buildMonthGrids, dayScore, parseISODate, toneOf } from '../utils/guidance-week';
import '../styles/daily-guidance.css';

const TONE_LABEL = { good: 'Favorável', neutral: 'Neutro', bad: 'Cautela' } as const;
const WEEKDAYS = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'];

export const DailyGuidanceCalendar: React.FC = () => {
  const [days, setDays] = useState<GuidanceWeekDay[] | null>(null);
  const [monthIdx, setMonthIdx] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const dayKey = useDayKey();

  useEffect(() => {
    let alive = true;
    // Na virada do dia, volta ao mês atual e fecha o detalhe aberto
    setMonthIdx(0);
    setSelected(null);
    apiService
      .getDailyGuidanceCalendar(60)
      .then((r) => alive && setDays(r.days))
      .catch(() => alive && setDays(null)); // sem mapa ou sem rede: não mostra o calendário
    return () => {
      alive = false;
    };
  }, [dayKey]);

  const grids = useMemo(() => (days ? buildMonthGrids(days) : []), [days]);
  if (!days || grids.length === 0) return null;

  const grid = grids[Math.min(monthIdx, grids.length - 1)];
  const picked = days.find((d) => d.date === selected) ?? null;
  const sorted = picked
    ? (Object.keys(picked.themes) as GuidanceTheme[]).sort((a, b) => picked.themes[b] - picked.themes[a])
    : [];

  return (
    <section className="dg-wrap" aria-labelledby="dgc-title">
      <div className="dgc-head">
        <h3 id="dgc-title" className="dg-h" style={{ margin: 0 }}>Calendário</h3>
        <div className="dgc-nav">
          <button type="button" aria-label="Mês anterior" disabled={monthIdx === 0}
                  onClick={() => { setMonthIdx(monthIdx - 1); setSelected(null); }}>‹</button>
          <span aria-live="polite" className="dgc-month">{grid.label}</span>
          <button type="button" aria-label="Próximo mês" disabled={monthIdx >= grids.length - 1}
                  onClick={() => { setMonthIdx(monthIdx + 1); setSelected(null); }}>›</button>
        </div>
      </div>

      <div className="dgc-grid" role="grid" aria-label={`Orientação de ${grid.label}`}>
        <div className="dgc-row" role="row">
          {WEEKDAYS.map((w, i) => <span key={i} role="columnheader" className="dgc-wd">{w}</span>)}
        </div>
        {grid.weeks.map((week, wi) => (
          <div key={wi} className="dgc-row" role="row">
            {week.map((cell, ci) => {
              if (!cell) return <span key={ci} role="gridcell" className="dgc-cell dgc-empty" />;
              if (!cell.data) {
                return <span key={ci} role="gridcell" className="dgc-cell dgc-off" aria-disabled="true">{cell.day}</span>;
              }
              const tone = toneOf(dayScore(cell.data));
              const on = selected === cell.iso;
              return (
                <button key={ci} type="button" role="gridcell" aria-selected={on}
                        aria-label={`${cell.day}: ${TONE_LABEL[tone]}, dia pessoal ${cell.data.personal_day}`}
                        className={`dgc-cell dgc-day${on ? ' dgc-on' : ''}`}
                        onClick={() => setSelected(on ? null : cell.iso)}>
                  <b>{cell.day}</b>
                  <i className={`dg-fill dg-${tone}`} style={{ width: 7, height: 7, borderRadius: '50%' }} />
                </button>
              );
            })}
          </div>
        ))}
      </div>
      <p className="dgc-legend" aria-hidden="true">
        <i className="dg-fill dg-good" /> Favorável <i className="dg-fill dg-neutral" /> Neutro <i className="dg-fill dg-bad" /> Cautela
      </p>

      {picked && (
        <div className="dg-card" role="region" aria-label="Detalhe do dia">
          <h4 className="dg-h">
            {parseISODate(picked.date).toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })}
          </h4>
          <p className="dgc-meta">
            Dia pessoal {picked.personal_day}
            {picked.moon_phase && picked.moon_sign ? ` · ${picked.moon_phase} em ${picked.moon_sign}` : ''}
            {picked.void_of_course.active ? ` · Lua fora de curso${picked.void_of_course.ends_at ? ` até ${picked.void_of_course.ends_at}` : ''}` : ''}
          </p>
          <ul className="dg-acts">
            {sorted.slice(0, 3).filter((t) => picked.themes[t] >= 0.2).map((t) => (
              <li key={t} className="dg-act"><span className="dg-dot dg-dot-fazer">✓</span><span>Bom para: {THEME_NAMES[t].toLowerCase()}</span></li>
            ))}
            {sorted.slice(-2).filter((t) => picked.themes[t] <= -0.2).map((t) => (
              <li key={t} className="dg-act"><span className="dg-dot dg-dot-evitar">!</span><span>Cuidado em: {THEME_NAMES[t].toLowerCase()}</span></li>
            ))}
          </ul>
          {picked.convergences[0] && <p className="dgc-meta">✨ {picked.convergences[0].why}</p>}
        </div>
      )}
    </section>
  );
};
