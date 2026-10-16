import React, { useEffect, useState } from 'react';
import { apiService } from '../services/api';
import type { BirthChartWheelData } from '../services/api';
import { ChartWheelGroup, cssPalette } from './chart-wheel-svg';
import { ChartDetails } from './chart-details';
import { hasData } from '../utils/chart-sheet';

interface BirthChartWheelProps {
  userData?: any;
  size?: number;
}

export const BirthChartWheel = ({ userData, size = 400 }: BirthChartWheelProps) => {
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

  const hovered = data?.planets.find(p => p.name === hoveredPlanet);

  return (
    <>
    <div style={{ position: 'relative', width: '100%', maxWidth: `${size}px`, aspectRatio: '1', margin: '0 auto' }}>
      <svg viewBox="0 0 400 400" style={{ width: '100%', height: '100%' }} role="img" aria-label="Roda do mapa natal">
        {data && <ChartWheelGroup data={data} palette={cssPalette} hoveredPlanet={hoveredPlanet} onHover={setHoveredPlanet} />}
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
    {hasData(data) && <ChartDetails data={data} userData={userData} />}
    </>
  );
};
