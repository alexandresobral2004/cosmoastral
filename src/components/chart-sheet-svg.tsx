import React from 'react';
import type { BirthChartWheelData } from '../services/api/types';
import {
  ASPECT_GLYPH, aspectGridCells, aspectGridItems, applyingLabel, elementModalityGrid, formatAngle, formatOrb,
  formatPosition, type Element, type Modality,
} from '../utils/chart-sheet';
import { ChartWheelGroup, asText, symbolOf as baseSymbolOf, type WheelPalette } from './chart-wheel-svg';

const symbolOf = (name: string) => asText(baseSymbolOf(name)); // sempre símbolo de texto no arquivo

export interface SheetHeader {
  name?: string;
  dateLabel?: string; // ex.: «sex., 8 de setembro de 2017»
  placeLabel?: string; // ex.: «Sobral (Ceará), BRA»
}

export const SHEET_WIDTH = 1200;
export const SHEET_HEIGHT = 1000;
const FONT = "'DejaVu Sans','Segoe UI Symbol','Noto Sans Symbols','Apple Symbols','Arial Unicode MS',Arial,sans-serif";
const ELEMENT_ROWS: Array<{ e: Element; label: string }> = [
  { e: 'fogo', label: 'Fo' }, { e: 'terra', label: 'Te' }, { e: 'ar', label: 'Ar' }, { e: 'agua', label: 'Ág' },
];
const MODALITY_COLS: Array<{ m: Modality; label: string }> = [
  { m: 'cardinal', label: 'C' }, { m: 'fixo', label: 'F' }, { m: 'mutavel', label: 'M' },
];

/**
 * Folha completa do mapa natal (cabeçalho, tabela de posições, quadro elemento × modalidade,
 * grade de aspectos e roda), pronta para virar PNG, SVG ou PDF. Cores sempre explícitas.
 */
export const ChartSheetSvg: React.FC<{ data: BirthChartWheelData; palette: WheelPalette; header?: SheetHeader }> = ({
  data, palette, header = {},
}) => {
  const meta = data.meta;
  const items = aspectGridItems(data.planets);
  const cells = aspectGridCells(items, data.aspects);
  const grid = elementModalityGrid(data.planets);
  const cusp = (n: number) => `${n}: ${formatAngle(data.houses[n - 1])}`;
  const CELL = 21;
  const GX = 24; // origem da grade de aspectos
  const GY = 685;
  const text = { fontFamily: FONT, fill: palette.foreground } as const;

  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={SHEET_WIDTH} height={SHEET_HEIGHT}
         viewBox={`0 0 ${SHEET_WIDTH} ${SHEET_HEIGHT}`} role="img" aria-label="Mapa natal">
      <rect width={SHEET_WIDTH} height={SHEET_HEIGHT} fill="#ffffff" />

      {/* Cabeçalho */}
      <text x="24" y="34" fontSize="20" fontWeight="700" {...text}>{header.name || 'Mapa natal'}</text>
      {header.dateLabel && <text x="24" y="58" fontSize="14" {...text}>{header.dateLabel}</text>}
      {header.placeLabel && <text x="24" y="78" fontSize="14" {...text}>{header.placeLabel}</text>}
      {meta && (
        <text x="24" y="98" fontSize="13" {...text}>{`${meta.longitude}, ${meta.latitude}`}</text>
      )}
      {meta && (
        <g fontSize="13" {...text}>
          <text x="330" y="58" fontFamily={FONT}>{`Horas: ${meta.local_time}`}</text>
          {meta.utc_time && <text x="330" y="78" fontFamily={FONT}>{`Tempo Univ.: ${meta.utc_time}`}</text>}
          {meta.sidereal_time && <text x="330" y="98" fontFamily={FONT}>{`Tempo Sid.: ${meta.sidereal_time}`}</text>}
        </g>
      )}
      <g fontSize="15" fontFamily={FONT} fill="#d63a3a">
        <text x="24" y="130">Mapa natal</text>
        <text x="24" y="150">{`Método: ${data.house_system}`}</text>
        {meta?.sun_sign && <text x="24" y="170">{`Signo Solar: ${meta.sun_sign}`}</text>}
        {meta?.ascendant_sign && <text x="24" y="190">{`Ascendente: ${meta.ascendant_sign}`}</text>}
      </g>

      {/* Tabela de posições */}
      <g>
        {data.planets.map((p, i) => (
          <g key={p.key} transform={`translate(24 ${220 + i * 20})`} fontSize="14" fontFamily={FONT}>
            <text x="0" y="0" fill={palette.primary} fontSize="16">{symbolOf(p.name)}</text>
            <text x="26" y="0" fill={palette.foreground}>{p.name}</text>
            <text x="170" y="0" fill={palette.primary}>{formatPosition(p)}</text>
          </g>
        ))}
        <text x="24" y={220 + data.planets.length * 20 + 6} fontSize="12.5" {...text}>
          {`AC ${formatAngle(data.ascendant)}   ${cusp(2)}   ${cusp(3)}`}
        </text>
        <text x="24" y={220 + data.planets.length * 20 + 24} fontSize="12.5" {...text}>
          {`MC ${formatAngle(data.midheaven)}   ${cusp(11)}   ${cusp(12)}`}
        </text>
      </g>

      {/* Quadro elemento × modalidade */}
      <g transform="translate(24 530)" fontSize="12" fontFamily={FONT}>
        {MODALITY_COLS.map((c, ci) => (
          <text key={c.m} x={70 + ci * 90} y="0" textAnchor="middle" fill={palette.muted}>{c.label}</text>
        ))}
        {ELEMENT_ROWS.map((r, ri) => (
          <g key={r.e} transform={`translate(0 ${ri * 26 + 18})`}>
            <text x="0" y="0" fill={palette.muted}>{r.label}</text>
            {MODALITY_COLS.map((c, ci) => (
              <text key={c.m} x={70 + ci * 90} y="0" textAnchor="middle" fill={palette[r.e]} fontSize="16">
                {grid[r.e][c.m].map((p) => symbolOf(p.name)).join(' ')}
              </text>
            ))}
          </g>
        ))}
      </g>

      {/* Grade de aspectos em triângulo (símbolo, orbe e A/S) */}
      <g transform={`translate(${GX} ${GY})`} fontFamily={FONT}>
        {items.map((it, i) => (
          <text key={it.key} x={i * CELL + CELL / 2} y={i * CELL + 15} textAnchor="middle" fontSize="13"
                fill={palette.primary}>
            {it.key === 'ascendant' ? 'AC' : it.key === 'midheaven' ? 'MC' : symbolOf(it.label)}
          </text>
        ))}
        {items.map((it, row) =>
          items.slice(0, row).map((_, col) => (
            <rect key={`${row}-${col}`} x={col * CELL} y={row * CELL} width={CELL} height={CELL}
                  fill="none" stroke={palette.border} strokeWidth="0.5" opacity="0.6" />
          )),
        )}
        {cells.map(({ row, col, aspect }) => {
          const color = aspect.type === 'square' || aspect.type === 'opposition' ? palette.tense
            : aspect.type === 'conjunction' ? palette.minor : palette.harmonious;
          const x = col * CELL;
          const y = row * CELL;
          return (
            <g key={`${row}-${col}`}>
              <text x={x + CELL / 2} y={y + 13} textAnchor="middle" fontSize="12" fill={color}>
                {ASPECT_GLYPH[aspect.type]}
              </text>
              <text x={x + 1.5} y={y + CELL - 2} fontSize="6.5" fill={palette.muted}>{formatOrb(aspect.orb)}</text>
              <text x={x + CELL - 1.5} y={y + CELL - 2} textAnchor="end" fontSize="7" fontWeight="700" fill={color}>
                {applyingLabel(aspect.applying)}
              </text>
            </g>
          );
        })}
      </g>

      {/* Roda */}
      <g transform="translate(415 95) scale(1.8)">
        <ChartWheelGroup data={data} palette={palette} textGlyphs />
      </g>

      <text x={SHEET_WIDTH - 20} y={SHEET_HEIGHT - 14} textAnchor="end" fontSize="11" fontFamily={FONT} fill={palette.muted}>
        CosmoAstral · Swiss Ephemeris · Placidus
      </text>
    </svg>
  );
};
