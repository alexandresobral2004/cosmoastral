import React from 'react';
import type { BirthChartWheelData, WheelAspectType } from '../services/api/types';
import { longitudeToAngle, midAngle, polar, spreadAngles } from '../utils/chart-wheel-geometry';
import { ELEMENT_OF, type Element } from '../utils/chart-sheet';
import { zodiacSigns } from './zodiac-icons';
import { planets as planetCatalog } from './planet-icons';

/** Desenho da roda do mapa natal, em um quadro de 400×400. Usado na tela e no arquivo baixado. */
export interface WheelPalette {
  border: string; foreground: string; primary: string; accent: string; card: string; muted: string;
  harmonious: string; tense: string; minor: string;
  fogo: string; terra: string; ar: string; agua: string;
}

/** Cores do tema atual (variáveis de CSS): só funcionam dentro da página. */
export const cssPalette: WheelPalette = {
  border: 'hsl(var(--border))', foreground: 'hsl(var(--foreground))', primary: 'hsl(var(--primary))',
  accent: 'hsl(var(--accent))', card: 'hsl(var(--card))', muted: 'hsl(var(--muted-foreground))',
  harmonious: '#2f6fd6', tense: '#d63a3a', minor: '#3f9b55',
  fogo: '#d9533d', terra: '#3f9b55', ar: '#d9a21b', agua: '#3d7bd9',
};

/** Cores fixas, para impressão e arquivo (fundo branco). */
export const printPalette: WheelPalette = {
  border: '#9aa3b2', foreground: '#160f24', primary: '#4a2d8f', accent: '#c46a00', card: '#ffffff', muted: '#5f6675',
  harmonious: '#2f6fd6', tense: '#d63a3a', minor: '#3f9b55',
  fogo: '#d9533d', terra: '#3f9b55', ar: '#d9a21b', agua: '#3d7bd9',
};

export const CX = 200;
export const CY = 200;
const R_OUTER = 192;
const R_SIGNS_INNER = 166;
const R_PLANETS = 143;
const R_HOUSE_NUMBERS = 108;
const R_ASPECTS = 88;

const EXTRA_SYMBOLS: Record<string, string> = { 'Nodo Norte': '☊', Quíron: '⚷' };
export const symbolOf = (name: string): string =>
  planetCatalog.find((p) => p.name === name)?.symbol ?? EXTRA_SYMBOLS[name] ?? name[0];

const aspectStyle = (type: WheelAspectType, palette: WheelPalette) => {
  switch (type) {
    case 'trine': return { color: palette.harmonious };
    case 'sextile': return { color: palette.harmonious, dash: '4 3' };
    case 'square': return { color: palette.tense };
    case 'opposition': return { color: palette.tense, dash: '1 0' };
    default: return { color: palette.minor, dash: '2 2' };
  }
};

/** Força símbolo de texto (e não emoji colorido) nos glifos: o seletor de variação U+FE0E. */
export const asText = (glyph: string): string => `${glyph}\uFE0E`;

interface Props {
  data: BirthChartWheelData;
  palette: WheelPalette;
  /** true no arquivo exportado, onde não há CSS para escolher a fonte dos símbolos. */
  textGlyphs?: boolean;
  hoveredPlanet?: string | null;
  onHover?: (name: string | null) => void;
}

export const ChartWheelGroup: React.FC<Props> = ({ data, palette, textGlyphs = false, hoveredPlanet = null, onHover }) => {
  const txt = (g: string) => (textGlyphs ? asText(g) : g);
  const trueAngles = data.planets.map((p) => longitudeToAngle(p.longitude, data.ascendant));
  const shownAngles = spreadAngles(trueAngles);
  const placed = data.planets.map((planet, i) => ({ planet, trueAngle: trueAngles[i], shownAngle: shownAngles[i] }));
  const ringColor = (element: Element) => palette[element];

  return (
    <g>
      <circle cx={CX} cy={CY} r={R_OUTER} fill="none" stroke={palette.border} strokeWidth="1" opacity="0.5" />
      <circle cx={CX} cy={CY} r={R_SIGNS_INNER} fill="none" stroke={palette.border} strokeWidth="1" opacity="0.5" />
      <circle cx={CX} cy={CY} r={R_ASPECTS} fill="none" stroke={palette.border} strokeWidth="1" opacity="0.5" />

      {/* Divisões e símbolos dos 12 signos (coloridos pelo elemento) */}
      {zodiacSigns.map((sign, i) => {
        const edge = longitudeToAngle(i * 30, data.ascendant);
        const middle = longitudeToAngle(i * 30 + 15, data.ascendant);
        const a = polar(CX, CY, R_SIGNS_INNER, edge);
        const b = polar(CX, CY, R_OUTER, edge);
        const label = polar(CX, CY, (R_OUTER + R_SIGNS_INNER) / 2, middle);
        const element = ELEMENT_OF[sign.name];
        return (
          <g key={sign.name}>
            <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={palette.border} strokeWidth="1" opacity="0.6" />
            <text x={label.x} y={label.y} textAnchor="middle" dominantBaseline="middle"
                  fill={element ? ringColor(element) : palette.primary} fontSize="16">
              {txt(sign.symbol)}
            </text>
          </g>
        );
      })}

      {/* Cúspides das 12 casas e seus números */}
      {data.houses.map((cusp, i) => {
        const angle = longitudeToAngle(cusp, data.ascendant);
        const axis = i === 0 || i === 6 || i === 9 || i === 3;
        const from = polar(CX, CY, R_ASPECTS, angle);
        const to = polar(CX, CY, R_SIGNS_INNER, angle);
        const next = data.houses[(i + 1) % 12];
        const numberPos = polar(CX, CY, R_HOUSE_NUMBERS, midAngle(angle, longitudeToAngle(next, data.ascendant)));
        return (
          <g key={`house-${i}`}>
            <line x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                  stroke={axis ? palette.foreground : palette.border}
                  strokeWidth={axis ? 1.6 : 1} opacity={axis ? 0.8 : 0.5} />
            <text x={numberPos.x} y={numberPos.y} textAnchor="middle" dominantBaseline="middle"
                  fill={palette.accent} fontSize="11" fontWeight="600">
              {i + 1}
            </text>
          </g>
        );
      })}

      {/* Eixos: Ascendente/Descendente e Meio do Céu/Fundo do Céu */}
      {[
        { label: 'ASC', longitude: data.ascendant },
        { label: 'DSC', longitude: data.ascendant + 180 },
        { label: 'MC', longitude: data.midheaven },
        { label: 'IC', longitude: data.midheaven + 180 },
      ].map(({ label, longitude }) => {
        const pos = polar(CX, CY, R_OUTER + 2, longitudeToAngle(longitude, data.ascendant));
        const left = label === 'ASC';
        const right = label === 'DSC';
        return (
          <text key={label} x={pos.x} y={pos.y}
                textAnchor={left ? 'end' : right ? 'start' : 'middle'}
                dominantBaseline={label === 'MC' ? 'auto' : label === 'IC' ? 'hanging' : 'middle'}
                fill={palette.foreground} fontSize="9" fontWeight="700">
            {label}
          </text>
        );
      })}

      {/* Linhas de aspecto entre as posições reais (vermelho = tenso, azul = harmônico) */}
      {data.aspects.map((aspect) => {
        const first = placed.find((p) => p.planet.key === aspect.planet1);
        const second = placed.find((p) => p.planet.key === aspect.planet2);
        if (!first || !second) return null;
        const a = polar(CX, CY, R_ASPECTS, first.trueAngle);
        const b = polar(CX, CY, R_ASPECTS, second.trueAngle);
        const style = aspectStyle(aspect.type, palette);
        return (
          <line key={`${aspect.planet1}-${aspect.planet2}`} x1={a.x} y1={a.y} x2={b.x} y2={b.y}
                stroke={style.color} strokeDasharray={style.dash} strokeWidth="1" opacity="0.7" />
        );
      })}

      {/* Planetas: marca na posição real e glifo no ângulo afastado */}
      {placed.map(({ planet, trueAngle, shownAngle }) => {
        const tick1 = polar(CX, CY, R_SIGNS_INNER, trueAngle);
        const tick2 = polar(CX, CY, R_SIGNS_INNER - 6, trueAngle);
        const glyph = polar(CX, CY, R_PLANETS, shownAngle);
        const active = hoveredPlanet === planet.name;
        return (
          <g key={planet.key}
             onMouseEnter={onHover ? () => onHover(planet.name) : undefined}
             onMouseLeave={onHover ? () => onHover(null) : undefined}
             className={onHover ? 'cursor-pointer' : undefined}>
            <line x1={tick1.x} y1={tick1.y} x2={tick2.x} y2={tick2.y} stroke={palette.accent} strokeWidth="1.5" />
            <circle cx={glyph.x} cy={glyph.y} r={active ? 13 : 11} fill={palette.card} stroke={palette.accent} strokeWidth="1.5" />
            <text x={glyph.x} y={glyph.y} textAnchor="middle" dominantBaseline="middle"
                  fill={palette.primary} fontSize={active ? 15 : 13}>
              {txt(symbolOf(planet.name))}
            </text>
            {planet.retrograde && (
              <text x={glyph.x + 9} y={glyph.y + 9} fontSize="7" fill={palette.accent} fontWeight="700">R</text>
            )}
          </g>
        );
      })}
    </g>
  );
};
