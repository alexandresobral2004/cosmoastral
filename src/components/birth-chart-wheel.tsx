import React, { useEffect, useMemo, useState } from 'react';
import { zodiacSigns } from './zodiac-icons';
import { planets as planetCatalog } from './planet-icons';
import { apiService } from '../services/api';
import type { BirthChartWheelData, WheelAspectType } from '../services/api';
import { longitudeToAngle, midAngle, polar, spreadAngles } from '../utils/chart-wheel-geometry';

interface BirthChartWheelProps {
  userData?: any;
  size?: number;
}

const CX = 200;
const CY = 200;
const R_OUTER = 192;
const R_SIGNS_INNER = 166;
const R_PLANETS = 143;
const R_HOUSE_NUMBERS = 108;
const R_ASPECTS = 88;

const ASPECT_STYLE: Record<WheelAspectType, { color: string; dash?: string }> = {
  conjunction: { color: 'hsl(var(--muted-foreground))' },
  sextile: { color: 'hsl(var(--primary))', dash: '4 3' },
  trine: { color: 'hsl(var(--primary))' },
  square: { color: 'hsl(var(--accent))', dash: '4 3' },
  opposition: { color: 'hsl(var(--accent))' },
};

const symbolOf = (name: string) => planetCatalog.find(p => p.name === name)?.symbol ?? name[0];

export const BirthChartWheel = ({ size = 400 }: BirthChartWheelProps) => {
  const [data, setData] = useState<BirthChartWheelData | null>(null);
  const [hoveredPlanet, setHoveredPlanet] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    apiService.getBirthChartWheel().then(result => {
      if (!cancelled) setData(result);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const placed = useMemo(() => {
    if (!data) return [];
    const trueAngles = data.planets.map(p => longitudeToAngle(p.longitude, data.ascendant));
    const shownAngles = spreadAngles(trueAngles);
    return data.planets.map((planet, i) => ({
      planet,
      trueAngle: trueAngles[i],
      shownAngle: shownAngles[i],
    }));
  }, [data]);

  const hovered = placed.find(p => p.planet.name === hoveredPlanet)?.planet;

  return (
    <div style={{ position: 'relative', width: '100%', maxWidth: `${size}px`, aspectRatio: '1', margin: '0 auto' }}>
      <svg viewBox="0 0 400 400" style={{ width: '100%', height: '100%' }} role="img" aria-label="Roda do mapa natal">
        <circle cx={CX} cy={CY} r={R_OUTER} fill="none" stroke="hsl(var(--border))" strokeWidth="1" opacity="0.5" />
        <circle cx={CX} cy={CY} r={R_SIGNS_INNER} fill="none" stroke="hsl(var(--border))" strokeWidth="1" opacity="0.5" />
        <circle cx={CX} cy={CY} r={R_ASPECTS} fill="none" stroke="hsl(var(--border))" strokeWidth="1" opacity="0.5" />

        {data && (
          <>
            {/* Divisões e símbolos dos 12 signos (começam em 0° de cada signo) */}
            {zodiacSigns.map((sign, i) => {
              const edge = longitudeToAngle(i * 30, data.ascendant);
              const middle = longitudeToAngle(i * 30 + 15, data.ascendant);
              const a = polar(CX, CY, R_SIGNS_INNER, edge);
              const b = polar(CX, CY, R_OUTER, edge);
              const label = polar(CX, CY, (R_OUTER + R_SIGNS_INNER) / 2, middle);
              return (
                <g key={sign.name}>
                  <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="hsl(var(--border))" strokeWidth="1" opacity="0.6" />
                  <text
                    x={label.x}
                    y={label.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="hsl(var(--primary))"
                    fontSize="16"
                  >
                    {sign.symbol}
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
              const numberPos = polar(
                CX,
                CY,
                R_HOUSE_NUMBERS,
                midAngle(angle, longitudeToAngle(next, data.ascendant))
              );
              return (
                <g key={`house-${i}`}>
                  <line
                    x1={from.x}
                    y1={from.y}
                    x2={to.x}
                    y2={to.y}
                    stroke={axis ? 'hsl(var(--foreground))' : 'hsl(var(--border))'}
                    strokeWidth={axis ? 1.6 : 1}
                    opacity={axis ? 0.8 : 0.5}
                  />
                  <text
                    x={numberPos.x}
                    y={numberPos.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="hsl(var(--accent))"
                    fontSize="11"
                    fontWeight="600"
                  >
                    {i + 1}
                  </text>
                </g>
              );
            })}

            {/* Rótulos do Ascendente e do Meio do Céu */}
            {[
              { label: 'ASC', longitude: data.ascendant },
              { label: 'MC', longitude: data.midheaven },
            ].map(({ label, longitude }) => {
              const pos = polar(CX, CY, R_OUTER + 2, longitudeToAngle(longitude, data.ascendant));
              return (
                <text
                  key={label}
                  x={pos.x}
                  y={pos.y}
                  textAnchor={label === 'ASC' ? 'end' : 'middle'}
                  dominantBaseline={label === 'MC' ? 'auto' : 'middle'}
                  fill="hsl(var(--foreground))"
                  fontSize="9"
                  fontWeight="700"
                >
                  {label}
                </text>
              );
            })}

            {/* Linhas de aspecto entre as posições reais */}
            {data.aspects.map(aspect => {
              const first = placed.find(p => p.planet.key === aspect.planet1);
              const second = placed.find(p => p.planet.key === aspect.planet2);
              if (!first || !second) return null;
              const a = polar(CX, CY, R_ASPECTS, first.trueAngle);
              const b = polar(CX, CY, R_ASPECTS, second.trueAngle);
              const style = ASPECT_STYLE[aspect.type];
              return (
                <line
                  key={`${aspect.planet1}-${aspect.planet2}`}
                  x1={a.x}
                  y1={a.y}
                  x2={b.x}
                  y2={b.y}
                  stroke={style.color}
                  strokeDasharray={style.dash}
                  strokeWidth="1"
                  opacity="0.7"
                />
              );
            })}

            {/* Planetas: marca na posição real e glifo no ângulo afastado */}
            {placed.map(({ planet, trueAngle, shownAngle }) => {
              const tick1 = polar(CX, CY, R_SIGNS_INNER, trueAngle);
              const tick2 = polar(CX, CY, R_SIGNS_INNER - 6, trueAngle);
              const glyph = polar(CX, CY, R_PLANETS, shownAngle);
              const active = hoveredPlanet === planet.name;
              return (
                <g
                  key={planet.key}
                  onMouseEnter={() => setHoveredPlanet(planet.name)}
                  onMouseLeave={() => setHoveredPlanet(null)}
                  className="cursor-pointer"
                >
                  <line x1={tick1.x} y1={tick1.y} x2={tick2.x} y2={tick2.y} stroke="hsl(var(--accent))" strokeWidth="1.5" />
                  <circle
                    cx={glyph.x}
                    cy={glyph.y}
                    r={active ? 13 : 11}
                    fill="hsl(var(--card))"
                    stroke="hsl(var(--accent))"
                    strokeWidth="1.5"
                  />
                  <text
                    x={glyph.x}
                    y={glyph.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="hsl(var(--primary))"
                    fontSize={active ? 15 : 13}
                  >
                    {symbolOf(planet.name)}
                  </text>
                  {planet.retrograde && (
                    <text x={glyph.x + 9} y={glyph.y + 9} fontSize="7" fill="hsl(var(--accent))" fontWeight="700">
                      R
                    </text>
                  )}
                </g>
              );
            })}
          </>
        )}
      </svg>

      {!data && (
        <p
          className="text-muted-foreground"
          style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 13 }}
        >
          Calculando mapa…
        </p>
      )}

      {hovered && (
        <div className="absolute top-2 left-1/2 transform -translate-x-1/2 bg-card backdrop-blur-md border border-border rounded-lg px-4 py-2 shadow-lg">
          <p className="text-foreground whitespace-nowrap text-sm">
            <span className="text-accent">{hovered.name}</span>
            {' em '}
            <span className="text-accent">{hovered.sign}</span>
            {` ${Math.floor(hovered.degree)}°${String(Math.round((hovered.degree % 1) * 60)).padStart(2, '0')}′`}
            {` · casa ${hovered.house}`}
            {hovered.retrograde ? ' · retrógrado' : ''}
          </p>
        </div>
      )}
    </div>
  );
};
