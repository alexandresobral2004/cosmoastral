import type { WheelAspect, WheelPlanet } from '@/services/api/types';
import {
  aspectGridCells, aspectGridItems, applyingLabel, chartFileName, dmsInSign, elementModalityGrid,
  formatAngle, formatOrb, formatPosition,
} from '@/utils/chart-sheet';

const planet = (key: string, name: string, sign: string, longitude: number, retrograde = false): WheelPlanet =>
  ({ key, name, sign, longitude, degree: longitude % 30, house: 1, retrograde });

describe('graus, minutos e segundos', () => {
  it('converte como a tabela do Astro.com (Sol 16 Vir 08′19″)', () => {
    // 16°08'19" de Virgem = 150 + 16 + 8/60 + 19/3600
    const lon = 150 + 16 + 8 / 60 + 19 / 3600;
    expect(dmsInSign(lon)).toEqual({ deg: 16, min: 8, sec: 19 });
    expect(formatPosition(planet('sun', 'Sol', 'Virgem', lon))).toBe('16 Vir 08′19″');
  });

  it('marca retrógrado com r e nunca mostra 60 segundos nem 30 graus', () => {
    const lon = 330 + 12 + 45 / 60 + 29 / 3600;
    expect(formatPosition(planet('neptune', 'Netuno', 'Peixes', lon, true))).toBe('12 Pei 45′29″r');
    expect(dmsInSign(23 + 25 / 60 + 59.9999 / 3600)).toEqual({ deg: 23, min: 26, sec: 0 }); // 25′60″ vira 26′00″
    expect(dmsInSign(29.99999999)).toEqual({ deg: 29, min: 59, sec: 59 });
    expect(dmsInSign(30)).toEqual({ deg: 0, min: 0, sec: 0 });
  });

  it('formata ângulos e orbes', () => {
    expect(formatAngle(240 + 21 + 49 / 60)).toBe('21 Sag 49′');
    expect(formatAngle(261.811)).toBe('21 Sag 49′'); // 21°48′40″ arredonda para 49′ (igual ao Astro.com)
    expect(formatAngle(29 + 59.7 / 60)).toBe('0 Tou 00′'); // vira o signo
    expect(formatAngle(359.9999)).toBe('0 Ári 00′'); // vira o zodíaco
    expect(formatAngle(-10)).toBe('20 Pei 00′');
    expect(formatOrb(1.3833)).toBe('1°23′');
    expect(formatOrb(-0.5)).toBe('0°30′');
  });
});

describe('elemento × modalidade', () => {
  it('distribui só os 10 planetas clássicos (nodo e Quíron ficam de fora)', () => {
    const ps = [
      planet('sun', 'Sol', 'Virgem', 166), planet('moon', 'Lua', 'Áries', 15),
      planet('saturn', 'Saturno', 'Sagitário', 261), planet('true_node', 'Nodo Norte', 'Leão', 144),
      planet('chiron', 'Quíron', 'Peixes', 357),
    ];
    const g = elementModalityGrid(ps);
    expect(g.terra.mutavel.map((p) => p.name)).toEqual(['Sol']);
    expect(g.fogo.cardinal.map((p) => p.name)).toEqual(['Lua']);
    expect(g.fogo.mutavel.map((p) => p.name)).toEqual(['Saturno']);
    expect(Object.values(g).flatMap((m) => Object.values(m)).flat()).toHaveLength(3);
  });
});

describe('grade de aspectos', () => {
  const ps = [planet('sun', 'Sol', 'Virgem', 166), planet('moon', 'Lua', 'Áries', 15), planet('mars', 'Marte', 'Virgem', 152)];
  const items = aspectGridItems(ps);
  const asp = (a: string, b: string): WheelAspect => ({ planet1: a, planet2: b, type: 'trine', orb: 1, applying: true });

  it('inclui AC e MC no fim e usa o triângulo inferior', () => {
    expect(items.map((i) => i.label)).toEqual(['Sol', 'Lua', 'Marte', 'AC', 'MC']);
    const cells = aspectGridCells(items, [asp('sun', 'moon'), asp('mars', 'sun'), asp('moon', 'ascendant')]);
    expect(cells.map((c) => [c.row, c.col])).toEqual([[1, 0], [2, 0], [3, 1]]);
    cells.forEach((c) => expect(c.row).toBeGreaterThan(c.col));
  });

  it('ignora aspectos com pontos desconhecidos', () => {
    expect(aspectGridCells(items, [asp('sun', 'lilith')])).toEqual([]);
  });

  it('rótulo A/S', () => {
    expect(applyingLabel(true)).toBe('A');
    expect(applyingLabel(false)).toBe('S');
    expect(applyingLabel(null)).toBe('');
    expect(applyingLabel(undefined)).toBe('');
  });
});

describe('nome do arquivo', () => {
  it('tira acentos e símbolos', () => {
    expect(chartFileName('Felipe Ribeiro Rocha')).toBe('mapa-natal-felipe-ribeiro-rocha');
    expect(chartFileName('José  D’Ávila!')).toBe('mapa-natal-jose-d-avila');
    expect(chartFileName('')).toBe('mapa-natal');
    expect(chartFileName(undefined)).toBe('mapa-natal');
  });
});
