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

      <h4 className="cd-h">Posições</h4>
      <div className="cd-scroll">
        <table className="cd-table">
          <thead><tr><th scope="col">Astro</th><th scope="col">Posição</th><th scope="col">Casa</th></tr></thead>
          <tbody>
            {data.planets.map((p) => (
              <tr key={p.key}>
                <th scope="row"><span aria-hidden="true">{symbolOf(p.name)}</span> {p.name}</th>
                <td>{formatPosition(p)}{p.retrograde ? ' (retrógrado)' : ''}</td>
                <td>{p.house}</td>
              </tr>
            ))}
            <tr><th scope="row">Ascendente</th><td>{formatAngle(data.ascendant)}</td><td>1</td></tr>
            <tr><th scope="row">Meio do Céu</th><td>{formatAngle(data.midheaven)}</td><td>10</td></tr>
          </tbody>
        </table>
      </div>

      <h4 className="cd-h">Elementos e modalidades</h4>
      <div className="cd-scroll">
        <table className="cd-table cd-em">
          <thead>
            <tr><th scope="col"><span className="cd-sr">Elemento</span></th>
              {MODALITIES.map((m) => <th key={m.m} scope="col">{m.label}</th>)}</tr>
          </thead>
          <tbody>
            {ELEMENTS.map((el) => (
              <tr key={el.e}>
                <th scope="row">{el.label}</th>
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

      <h4 className="cd-h">Aspectos</h4>
      <p className="cd-note">
        Cada célula mostra o aspecto, a distância até o ângulo exato e <b>A</b> (aplicativo, está se formando) ou{' '}
        <b>S</b> (separativo, está se desfazendo).
      </p>
      <div className="cd-scroll">
        <table className="cd-table cd-aspects" aria-label="Grade de aspectos entre os astros">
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
    </section>
  );
};
