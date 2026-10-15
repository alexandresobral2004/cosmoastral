/**
 * Geometria da roda do mapa natal.
 * Convenção: o Ascendente fica à esquerda (180°) e as longitudes crescem no sentido anti-horário.
 */

export const normalizeDeg = (deg: number): number => ((deg % 360) + 360) % 360;

/** Ângulo (graus, anti-horário a partir de +x) em que uma longitude eclíptica é desenhada. */
export const longitudeToAngle = (longitude: number, ascendant: number): number =>
  normalizeDeg(180 + (longitude - ascendant));

/** Coordenadas SVG (y para baixo) de um ponto no círculo. */
export const polar = (cx: number, cy: number, radius: number, angleDeg: number) => {
  const rad = (angleDeg * Math.PI) / 180;
  return { x: cx + radius * Math.cos(rad), y: cy - radius * Math.sin(rad) };
};

/** Ponto médio angular entre duas cúspides consecutivas (para posicionar o número da casa). */
export const midAngle = (start: number, end: number): number =>
  normalizeDeg(start + normalizeDeg(end - start) / 2);

/**
 * Afasta ângulos muito próximos para os glifos não se sobreporem.
 * Devolve os ângulos de exibição na mesma ordem da entrada.
 */
export const spreadAngles = (angles: number[], minSeparation = 9, iterations = 60): number[] => {
  const order = angles.map((_, i) => i).sort((a, b) => angles[a] - angles[b]);
  const shown = order.map(i => angles[i]);
  const n = shown.length;
  if (n < 2) return [...angles];

  for (let step = 0; step < iterations; step++) {
    let moved = false;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      const gap = normalizeDeg(shown[j] - shown[i]);
      if (n > 1 && gap < minSeparation) {
        const push = (minSeparation - gap) / 2;
        shown[i] = normalizeDeg(shown[i] - push);
        shown[j] = normalizeDeg(shown[j] + push);
        moved = true;
      }
    }
    if (!moved) break;
  }

  const result = new Array<number>(n);
  order.forEach((originalIndex, k) => {
    result[originalIndex] = shown[k];
  });
  return result;
};
