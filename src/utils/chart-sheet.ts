/**
 * Dados derivados para a folha do mapa natal: posições em graus/minutos/segundos,
 * quadro elemento × modalidade e grade de aspectos em triângulo.
 */
import type { BirthChartWheelData, WheelAspect, WheelAspectType, WheelPlanet } from '../services/api/types';

export const SIGNS = ['Áries', 'Touro', 'Gêmeos', 'Câncer', 'Leão', 'Virgem', 'Libra', 'Escorpião', 'Sagitário', 'Capricórnio', 'Aquário', 'Peixes'];
export const SIGN_ABBR: Record<string, string> = {
  Áries: 'Ári', Touro: 'Tou', Gêmeos: 'Gêm', Câncer: 'Câc', Leão: 'Leã', Virgem: 'Vir', Libra: 'Lib',
  Escorpião: 'Esc', Sagitário: 'Sag', Capricórnio: 'Cap', Aquário: 'Aqu', Peixes: 'Pei',
};
export type Element = 'fogo' | 'terra' | 'ar' | 'agua';
export type Modality = 'cardinal' | 'fixo' | 'mutavel';
export const ELEMENT_OF: Record<string, Element> = {
  Áries: 'fogo', Leão: 'fogo', Sagitário: 'fogo', Touro: 'terra', Virgem: 'terra', Capricórnio: 'terra',
  Gêmeos: 'ar', Libra: 'ar', Aquário: 'ar', Câncer: 'agua', Escorpião: 'agua', Peixes: 'agua',
};
export const MODALITY_OF: Record<string, Modality> = {
  Áries: 'cardinal', Câncer: 'cardinal', Libra: 'cardinal', Capricórnio: 'cardinal',
  Touro: 'fixo', Leão: 'fixo', Escorpião: 'fixo', Aquário: 'fixo',
  Gêmeos: 'mutavel', Virgem: 'mutavel', Sagitário: 'mutavel', Peixes: 'mutavel',
};

export interface Dms { deg: number; min: number; sec: number }

/** Graus, minutos e segundos de uma longitude dentro do signo (0–29°59′59″), com o vai-um dos 60 certo. */
export const dmsInSign = (longitude: number): Dms => {
  const inSign = ((longitude % 30) + 30) % 30;
  let total = Math.round(inSign * 3600);
  if (total >= 30 * 3600) total = 30 * 3600 - 1; // nunca vira 30°00′00″
  return { deg: Math.floor(total / 3600), min: Math.floor((total % 3600) / 60), sec: total % 60 };
};

const pad2 = (n: number) => String(n).padStart(2, '0');

/** «16 Vir 08′19″» (com «r» no fim se retrógrado), como na tabela do Astro.com. */
export const formatPosition = (planet: WheelPlanet): string => {
  const { deg, min, sec } = dmsInSign(planet.longitude);
  return `${deg} ${SIGN_ABBR[planet.sign] ?? planet.sign.slice(0, 3)} ${pad2(min)}′${pad2(sec)}″${planet.retrograde ? 'r' : ''}`;
};

/** Cúspide ou ângulo, arredondado ao minuto mais próximo (como no mapa impresso): «21 Sag 49′». */
export const formatAngle = (longitude: number): string => {
  const totalMinutes = Math.round((((longitude % 360) + 360) % 360) * 60) % 21600; // 29°59′40″ vira 0°00′ do signo seguinte
  const sign = SIGNS[Math.floor(totalMinutes / 1800)];
  const inSign = totalMinutes % 1800;
  return `${Math.floor(inSign / 60)} ${SIGN_ABBR[sign]} ${pad2(inSign % 60)}′`;
};

/** Distância (orbe) em «1°23′». */
export const formatOrb = (orb: number): string => {
  const total = Math.round(Math.abs(orb) * 60);
  return `${Math.floor(total / 60)}°${pad2(total % 60)}′`;
};

// ---------------------------------------------------------------- elemento × modalidade
export const CLASSIC_PLANETS = ['sun', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto'];

export type ElementGrid = Record<Element, Record<Modality, WheelPlanet[]>>;

export const elementModalityGrid = (planets: WheelPlanet[]): ElementGrid => {
  const grid = {} as ElementGrid;
  (['fogo', 'terra', 'ar', 'agua'] as Element[]).forEach((e) => {
    grid[e] = { cardinal: [], fixo: [], mutavel: [] };
  });
  planets.filter((p) => CLASSIC_PLANETS.includes(p.key)).forEach((p) => {
    const e = ELEMENT_OF[p.sign];
    const m = MODALITY_OF[p.sign];
    if (e && m) grid[e][m].push(p);
  });
  return grid;
};

// ---------------------------------------------------------------- grade de aspectos
export interface GridItem { key: string; label: string }

export const aspectGridItems = (planets: WheelPlanet[]): GridItem[] => [
  ...planets.map((p) => ({ key: p.key, label: p.name })),
  { key: 'ascendant', label: 'AC' },
  { key: 'midheaven', label: 'MC' },
];

export interface GridCell { row: number; col: number; aspect: WheelAspect }

/** Células do triângulo inferior: linha = item mais abaixo, coluna = item mais à esquerda. */
export const aspectGridCells = (items: GridItem[], aspects: WheelAspect[]): GridCell[] => {
  const index = new Map(items.map((it, i) => [it.key, i]));
  const cells: GridCell[] = [];
  for (const aspect of aspects) {
    const a = index.get(aspect.planet1);
    const b = index.get(aspect.planet2);
    if (a === undefined || b === undefined || a === b) continue;
    cells.push({ row: Math.max(a, b), col: Math.min(a, b), aspect });
  }
  return cells;
};

export const ASPECT_GLYPH: Record<WheelAspectType, string> = {
  conjunction: '☌', sextile: '✱', square: '□', trine: '△', opposition: '☍',
};
export const ASPECT_NAME: Record<WheelAspectType, string> = {
  conjunction: 'Conjunção', sextile: 'Sextil', square: 'Quadratura', trine: 'Trígono', opposition: 'Oposição',
};
export const applyingLabel = (applying?: boolean | null): string =>
  applying === true ? 'A' : applying === false ? 'S' : '';
export const applyingName = (applying?: boolean | null): string =>
  applying === true ? 'aplicativo (se formando)' : applying === false ? 'separativo (se desfazendo)' : '';

/** Nome do arquivo baixado: «mapa-natal-nome-da-pessoa». */
export const chartFileName = (name?: string): string => {
  const slug = (name ?? '')
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  return slug ? `mapa-natal-${slug}` : 'mapa-natal';
};

export const hasData = (d: BirthChartWheelData | null | undefined): d is BirthChartWheelData =>
  !!d && Array.isArray(d.planets) && d.planets.length > 0;
