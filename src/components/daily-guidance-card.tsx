'use client';

import React, { useEffect, useState } from 'react';
import { apiService } from '../services/api';
import type { DailyGuidance, GuidanceTheme } from '../services/api';
import { useDayKey } from '../hooks/useDayKey';
import '../styles/daily-guidance.css';

const THEME_META: Record<GuidanceTheme, { nome: string; icone: string }> = {
  comunicacao: { nome: 'Comunicação', icone: '💬' },
  trabalho: { nome: 'Trabalho', icone: '💼' },
  amor: { nome: 'Amor', icone: '❤️' },
  dinheiro: { nome: 'Dinheiro', icone: '💰' },
  emocao: { nome: 'Emoções', icone: '🌊' },
  energia: { nome: 'Energia', icone: '⚡' },
};
const THEME_ORDER: GuidanceTheme[] = ['comunicacao', 'trabalho', 'amor', 'dinheiro', 'emocao', 'energia'];

// Cor sempre acompanhada de rótulo (acessibilidade): verde, âmbar e vermelho.
const tone = (v: number) => (v >= 0.2 ? 'good' : v > -0.2 ? 'neutral' : 'bad');
const barWidth = (v: number) => `${Math.round(((v + 1) / 2) * 100)}%`;

interface DailyGuidanceCardProps {
  /** Entrega a leitura ao painel quando ela chega (null se não houver mapa ou rede). */
  onGuidance?: (guidance: DailyGuidance | null) => void;
}

export const DailyGuidanceCard: React.FC<DailyGuidanceCardProps> = ({ onGuidance }) => {
  const [data, setData] = useState<DailyGuidance | null>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [helpful, setHelpful] = useState<boolean | null>(null);
  const dayKey = useDayKey();

  useEffect(() => {
    let alive = true;
    setState('loading');
    setHelpful(null);
    apiService
      .getDailyGuidance()
      .then((d) => {
        if (!alive) return;
        setData(d);
        setHelpful(d.helpful);
        onGuidance?.(d);
        setState('ready');
      })
      .catch(() => {
        if (!alive) return;
        onGuidance?.(null);
        setState('error');
      });
    return () => {
      alive = false;
    };
  // Refaz a busca quando o dia de Brasília muda. onGuidance fica de fora: o pai troca a função a cada render.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dayKey]);

  const rate = async (value: boolean) => {
    if (!data) return;
    setHelpful(value);
    try {
      await apiService.sendDailyGuidanceFeedback(data.date, value);
    } catch {
      /* a avaliação é opcional: segue sem mostrar erro */
    }
  };

  if (state === 'loading') {
    return (
      <section className="dg-card dg-skeleton" aria-busy="true" aria-label="Carregando orientação do dia">
        <div className="dg-sk-line dg-sk-title" />
        <div className="dg-sk-line" />
        <div className="dg-sk-line dg-sk-short" />
      </section>
    );
  }
  if (state === 'error' || !data) return null; // sem mapa ou sem rede: o resto do painel segue normal

  const voc = data.sky.void_of_course;
  return (
    <section className="dg-wrap" aria-labelledby="dg-title">
      <div className="dg-chips" role="list">
        {data.sky.moon_phase && data.sky.moon_sign && (
          <span className="dg-chip" role="listitem">🌙 {data.sky.moon_phase} em {data.sky.moon_sign}</span>
        )}
        {data.sky.mercury_retrograde && (
          <span className="dg-chip dg-chip-warn" role="listitem">☿ Mercúrio retrógrado</span>
        )}
        {voc.active && (
          <span className="dg-chip dg-chip-warn" role="listitem">
            ⏳ Lua fora de curso{voc.ends_at ? ` até ${voc.ends_at}` : ''}
          </span>
        )}
      </div>

      <div className="dg-card dg-hero">
        <span className="dg-kicker">Orientação do dia</span>
        <h3 id="dg-title" className="dg-title">{data.texto.clima}</h3>
        <div className="dg-nums" aria-label="Seus ciclos numerológicos de hoje">
          <div className="dg-num"><b>{data.personal.day}</b><span>Dia pessoal</span></div>
          <div className="dg-num"><b>{data.personal.month}</b><span>Mês pessoal</span></div>
          <div className="dg-num"><b>{data.personal.year}</b><span>Ano pessoal</span></div>
        </div>
      </div>

      {data.convergences.length > 0 && (
        <div className="dg-seal" role="note">
          <span aria-hidden="true">✨</span>
          <div>
            <b>Convergência: {THEME_META[data.convergences[0].theme].nome.toLowerCase()}</b>
            <p>{data.convergences[0].why}</p>
          </div>
        </div>
      )}

      <div className="dg-card">
        <h4 className="dg-h">O que fazer e evitar</h4>
        <ul className="dg-acts">
          {data.texto.acoes.map((a, i) => (
            <li key={i} className="dg-act">
              <span className={`dg-dot dg-dot-${a.tipo}`} aria-label={a.tipo === 'fazer' ? 'Fazer' : 'Evitar'}>
                {a.tipo === 'fazer' ? '✓' : '!'}
              </span>
              <span>{a.texto}</span>
            </li>
          ))}
        </ul>
      </div>

      <h4 className="dg-h dg-h-out">Por tema</h4>
      <div className="dg-themes">
        {THEME_ORDER.map((t) => (
          <div key={t} className="dg-theme">
            <small>{THEME_META[t].icone} {THEME_META[t].nome}</small>
            <div className="dg-bar" aria-hidden="true">
              <i className={`dg-fill dg-${tone(data.themes[t])}`} style={{ width: barWidth(data.themes[t]) }} />
            </div>
            <span className="dg-label">{data.labels[t]}</span>
          </div>
        ))}
      </div>

      <div className="dg-feedback">
        <span>Esta leitura foi útil?</span>
        <span className="dg-fb-btns">
          <button type="button" aria-pressed={helpful === true} onClick={() => rate(true)} aria-label="Foi útil">👍</button>
          <button type="button" aria-pressed={helpful === false} onClick={() => rate(false)} aria-label="Não foi útil">👎</button>
        </span>
      </div>
      <p className="dg-disclaimer">
        Orientação para reflexão e planejamento, baseada em tendências. Os astros inclinam, mas não determinam: não substitui aconselhamento profissional. Para questões de saúde, procure sempre um médico.
      </p>
    </section>
  );
};
