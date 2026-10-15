import { longitudeToAngle, midAngle, normalizeDeg, polar, spreadAngles } from '@/utils/chart-wheel-geometry';

describe('chart-wheel-geometry', () => {
  it('coloca o Ascendente à esquerda e cresce no sentido anti-horário', () => {
    expect(longitudeToAngle(178.7, 178.7)).toBeCloseTo(180);
    expect(longitudeToAngle(268.7, 178.7)).toBeCloseTo(270); // 90° depois do Asc: embaixo
    expect(longitudeToAngle(88.7, 178.7)).toBeCloseTo(90); // 90° antes do Asc: em cima
  });

  it('converte para coordenadas SVG com y invertido', () => {
    const left = polar(200, 200, 100, 180);
    expect(left.x).toBeCloseTo(100);
    expect(left.y).toBeCloseTo(200);
    const top = polar(200, 200, 100, 90);
    expect(top.y).toBeCloseTo(100);
  });

  it('calcula ponto médio atravessando 0°/360°', () => {
    expect(midAngle(350, 10)).toBeCloseTo(0);
    expect(normalizeDeg(-10)).toBe(350);
  });

  it('afasta planetas próximos e preserva a ordem de entrada', () => {
    const input = [100, 101, 102, 250];
    const out = spreadAngles(input, 9);
    expect(out).toHaveLength(4);
    for (const [a, b] of [[0, 1], [1, 2]]) {
      expect(normalizeDeg(out[b] - out[a])).toBeGreaterThanOrEqual(8.9);
    }
    expect(out[3]).toBeCloseTo(250);
  });
});
