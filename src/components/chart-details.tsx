'use client';

import React, { useMemo, useState } from 'react';
import type { BirthChartWheelData } from '../services/api/types';
import {
  ASPECT_GLYPH, ASPECT_NAME, aspectGridCells, aspectGridItems, applyingLabel, applyingName, chartFileName,
  elementModalityGrid, formatAngle, formatOrb, formatPosition, type Element, type Modality,
} from '../utils/chart-sheet';
import { symbolOf } from './chart-wheel-svg';
import type { SheetHeader } from './chart-sheet-svg';
import { downloadChart, type ChartFormat } from '../utils/download-chart';
import '../styles/chart-details.css';

const ELEMENTS: Array<{ e: Element; label: string }> = [
  { e: 'fogo', label: 'Fogo' }, { e: 'terra', label: 'Terra' }, { e: 'ar', label: 'Ar' }, { e: 'agua', label: 'Água' },
];
const MODALITIES: Array<{ m: Modality; label: string }> = [
  { m: 'cardinal', label: 'Cardinal' }, { m: 'fixo', label: 'Fixo' }, { m: 'mutavel', label: 'Mutável' },
];

/** Significado em uma ou duas frases, para quem não conhece astrologia. */
const ELEMENT_TEXT: Record<Element, string> = {
  fogo: 'Energia, entusiasmo e iniciativa. É o que move você a agir, começar coisas e inspirar os outros.',
  terra: 'Praticidade e constância. Traz os pés no chão, o cuidado com o concreto e a paciência para construir.',
  ar: 'Ideias, conversa e curiosidade. Fala do jeito de pensar, de trocar com as pessoas e de se conectar.',
  agua: 'Emoção e sensibilidade. Fala de intuição, de vínculos e de como você sente o que acontece ao redor.',
};
const MODALITY_TEXT: Record<Modality, string> = {
  cardinal: 'Dá o primeiro passo. Gosta de iniciar projetos e provocar mudanças.',
  fixo: 'Sustenta e persiste. Mantém o que foi começado, com firmeza e lealdade.',
  mutavel: 'Adapta-se e ajusta o caminho. Tem flexibilidade para mudar de rota e fechar ciclos.',
};

export const headerFromUser = (userData: any): SheetHeader => {
  const raw = userData?.birthDate;
  const date = raw ? new Date(raw) : null;
  return {
    name: userData?.name,
    dateLabel: date && !Number.isNaN(date.getTime())
      ? date.toLocaleDateString('pt-BR', { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' })
      : undefined,
    placeLabel: userData?.birthPlace,
  };
};

export const ChartDetails: React.FC<{ data: BirthChartWheelData; userData?: any }> = ({ data, userData }) => {
  const [busy, setBusy] = useState<ChartFormat | null>(null);
  const [error, setError] = useState('');
  const items = useMemo(() => aspectGridItems(data.planets), [data.planets]);
  const cells = useMemo(() => aspectGridCells(items, data.aspects), [items, data.aspects]);
  const grid = useMemo(() => elementModalityGrid(data.planets), [data.planets]);
  const elementCount = (e: Element) => MODALITIES.reduce((n, m) => n + grid[e][m.m].length, 0);
  const modalityCount = (m: Modality) => ELEMENTS.reduce((n, el) => n + grid[el.e][m].length, 0);
  const topElement = Math.max(...ELEMENTS.map((el) => elementCount(el.e)));
  const topModality = Math.max(...MODALITIES.map((m) => modalityCount(m.m)));
  const cellAt = (row: number, col: number) => cells.find((c) => c.row === row && c.col === col)?.aspect;

  const download = async (format: ChartFormat) => {
    setBusy(format);
    setError('');
    try {
      await downloadChart(format, data, headerFromUser(userData), chartFileName(userData?.name));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Não foi possível baixar o mapa.');
    } finally {
      setBusy(null);
    }
  };

  return (
    <section className="cd" aria-label="Detalhes do mapa natal">
      <div className="cd-actions">
        <span className="cd-actions-label">Baixar o meu mapa</span>
        {(['png', 'pdf', 'svg'] as ChartFormat[]).map((f) => (
          <button key={f} type="button" className="cd-btn" disabled={busy !== null} onClick={() => download(f)}>
            {busy === f ? 'Gerando…' : f.toUpperCase()}
          </button>
        ))}
      </div>
      {error && <p role="alert" className="cd-error">{error}</p>}

      {data.meta && (
        <p className="cd-meta">
          {`${data.house_system} · hora local ${data.meta.local_time}`}
          {data.meta.utc_time ? ` · UT ${data.meta.utc_time}` : ''}
          {data.meta.sidereal_time ? ` · tempo sideral ${data.meta.sidereal_time}` : ''}
          {` · ${data.meta.longitude}, ${data.meta.latitude}`}
        </p>
      )}

      <div className="cd-pair">
        <div className="cd-card">
          <h4 className="cd-title">Posições</h4>
          <div className="cd-scroll">
            <table className="cd-table cd-positions">
              <thead><tr><th scope="col">Astro</th><th scope="col">Posição</th><th scope="col">Casa</th></tr></thead>
              <tbody>
                {data.planets.map((p) => (
                  <tr key={p.key}>
                    <th scope="row"><span className="cd-sym" aria-hidden="true">{symbolOf(p.name)}</span>{p.name}</th>
                    <td>{formatPosition(p)}{p.retrograde ? <em className="cd-retro"> retrógrado</em> : null}</td>
                    <td className="cd-house">{p.house}</td>
                  </tr>
                ))}
                <tr><th scope="row"><span className="cd-sym" aria-hidden="true">AC</span>Ascendente</th><td>{formatAngle(data.ascendant)}</td><td className="cd-house">1</td></tr>
                <tr><th scope="row"><span className="cd-sym" aria-hidden="true">MC</span>Meio do Céu</th><td>{formatAngle(data.midheaven)}</td><td className="cd-house">10</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div className="cd-card">
          <h4 className="cd-title">Elementos e modalidades</h4>
          <p className="cd-lead">Mostram o jeito de agir do seu mapa. Quanto mais astros em um grupo, mais forte é aquele traço.</p>

          <div className="cd-scroll">
            <table className="cd-table cd-em">
              <thead>
                <tr><th scope="col"><span className="cd-sr">Elemento</span></th>
                  {MODALITIES.map((m) => <th key={m.m} scope="col">{m.label}</th>)}</tr>
              </thead>
              <tbody>
                {ELEMENTS.map((el) => (
                  <tr key={el.e}>
                    <th scope="row"><span className={`cd-dot cd-${el.e}`} aria-hidden="true" />{el.label}</th>
                    {MODALITIES.map((m) => (
                      <td key={m.m}>{grid[el.e][m.m].map((p) => (
                        <span key={p.key} title={p.name} className={`cd-glyph cd-${el.e}`}>{symbolOf(p.name)}</span>
                      ))}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h5 className="cd-sub">Os quatro elementos</h5>
          <dl className="cd-tiles cd-tiles-2">
            {ELEMENTS.map((el) => (
              <div key={el.e} className={`cd-tile cd-tile-${el.e}${elementCount(el.e) === topElement && topElement > 0 ? ' cd-top' : ''}`}>
                <dt>{el.label}<span className="cd-count">{elementCount(el.e)} {elementCount(el.e) === 1 ? 'astro' : 'astros'}</span></dt>
                <dd>{ELEMENT_TEXT[el.e]}</dd>
              </div>
            ))}
          </dl>

          <h5 className="cd-sub">As três modalidades</h5>
          <dl className="cd-tiles cd-tiles-3">
            {MODALITIES.map((m) => (
              <div key={m.m} className={`cd-tile cd-tile-mod${modalityCount(m.m) === topModality && topModality > 0 ? ' cd-top' : ''}`}>
                <dt>{m.label}<span className="cd-count">{modalityCount(m.m)} {modalityCount(m.m) === 1 ? 'astro' : 'astros'}</span></dt>
                <dd>{MODALITY_TEXT[m.m]}</dd>
              </div>
            ))}
          </dl>
        </div>
      </div>

      <div className="cd-card cd-card-aspects">
      <h4 className="cd-title">Aspectos</h4>
      <p className="cd-lead">
        Cada célula mostra o aspecto, a distância até o ângulo exato e <b>A</b> (aplicativo, está se formando) ou{' '}
        <b>S</b> (separativo, está se desfazendo).
      </p>
      <div className="cd-scroll">
        <table className="cd-table cd-aspects" aria-label="Grade de aspectos entre os astros">
          <thead>
            <tr>
              <td aria-hidden="true" />
              {items.slice(0, -1).map((col) => (
                <th key={col.key} scope="col">
                  {col.key === 'ascendant' || col.key === 'midheaven' ? col.label : symbolOf(col.label)}
                  <span className="cd-sr"> {col.label}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {items.map((row, r) => (
              <tr key={row.key}>
                <th scope="row">{row.key === 'ascendant' || row.key === 'midheaven' ? row.label : symbolOf(row.label)}
                  <span className="cd-sr"> {row.label}</span></th>
                {items.slice(0, r).map((col, c) => {
                  const a = cellAt(r, c);
                  return (
                    <td key={col.key}>
                      {a && (
                        <span className={`cd-asp cd-asp-${a.type}`}
                              title={`${ASPECT_NAME[a.type]} entre ${col.label} e ${row.label}, ${formatOrb(a.orb)}${a.applying == null ? '' : `, ${applyingName(a.applying)}`}`}>
                          <span aria-hidden="true">{ASPECT_GLYPH[a.type]}</span>
                          <small>{formatOrb(a.orb)}{applyingLabel(a.applying) ? ` ${applyingLabel(a.applying)}` : ''}</small>
                          <span className="cd-sr">{ASPECT_NAME[a.type]} entre {col.label} e {row.label}</span>
                        </span>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      </div>
    </section>
  );
};
