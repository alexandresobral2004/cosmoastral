export interface BirthData {
  name: string;
  birth_date: string; // ISO format
  birth_time: string; // "HH:MM"
  birth_place: string;
  latitude: number;
  longitude: number;
}

export interface UserRegisterData {
  email: string;
  password?: string;
  name: string;
  birth_data: BirthData;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}

export interface BirthChartResponse {
  id: number;
  user_id: number;
  name: string;
  birth_date: string;
  birth_time: string;
  birth_place: string;
  latitude: number;
  longitude: number;
  sun_sign: string;
  moon_sign: string;
  ascendant_sign: string;
  sun_degree?: number;
  moon_degree?: number;
  ascendant_degree?: number;
  // Planetas principais
  mercury_sign?: string;
  mercury_degree?: number;
  venus_sign?: string;
  venus_degree?: number;
  mars_sign?: string;
  mars_degree?: number;
  jupiter_sign?: string;
  jupiter_degree?: number;
  saturn_sign?: string;
  saturn_degree?: number;
  uranus_sign?: string;
  uranus_degree?: number;
  neptune_sign?: string;
  neptune_degree?: number;
  pluto_sign?: string;
  pluto_degree?: number;
  midheaven_sign?: string;
  midheaven_degree?: number;
  planets_conjunct_midheaven?: string[];
  uranus_on_midheaven?: boolean;
  // Nodos Lunares
  north_node_sign?: string;
  north_node_degree?: number;
  south_node_sign?: string;
  south_node_degree?: number;
  // Quíron (a ferida do curador)
  chiron_sign?: string;
  chiron_degree?: number;
  is_primary: boolean;
  created_at: string;
  updated_at?: string;
}

export type WheelAspectType = 'conjunction' | 'sextile' | 'square' | 'trine' | 'opposition';

export interface WheelPlanet {
  key: string;
  name: string;
  longitude: number;
  sign: string;
  degree: number;
  house: number;
  retrograde: boolean;
}

export interface WheelAspect {
  planet1: string;
  planet2: string;
  type: WheelAspectType;
  orb: number;
  /** true = se formando (aplicativo), false = se desfazendo (separativo), null = desconhecido */
  applying?: boolean | null;
}

export interface WheelMeta {
  local_time: string;
  utc_time: string | null;
  sidereal_time: string | null;
  latitude: string;
  longitude: string;
  timezone: string | null;
  sun_sign: string | null;
  ascendant_sign: string | null;
}

export interface BirthChartWheelData {
  house_system: string;
  ascendant: number;
  midheaven: number;
  houses: number[];
  planets: WheelPlanet[];
  aspects: WheelAspect[];
  meta?: WheelMeta;
}

export interface NumerologyReportSource {
  obra: string;
  autor: string;
  paginas: string;
}

export interface NumerologyReportBlock {
  tipo: string;
  titulo: string;
  texto: string;
  fonte: NumerologyReportSource | null;
}

export interface NumerologyReportItem {
  rotulo: string;
  numero: number | null;
  blocos: NumerologyReportBlock[];
}

export interface NumerologyReportSection {
  id: string;
  titulo: string;
  /** O que esta parte do relatório veio mostrar. */
  proposito?: string;
  introducao?: { texto: string; fonte?: NumerologyReportSource };
  itens: NumerologyReportItem[];
}

export interface NumerologyReportHighlight {
  chave: string;
  rotulo: string;
  numero: number;
  palavras: string;
}

export interface NumerologyReportCycle {
  id: string;
  numero: number;
  inicio: number;
  fim: number | null;
}

export interface NumerologyGradePinnacle {
  number: number;
  start_age: number;
  end_age: number;
  start_year: number;
  end_year: number;
}

export interface NumerologyGradeYear {
  year: number;
  physical_age: number;
  personal_year: number;
  letter_transit: { letter: string; number: number };
}

/** Mapa em grade: o formato de tabela e losango que os numerólogos desenham. */
export interface NumerologyGrade {
  vibracoes: Array<{ rotulo: string; cadeia: number[] }>;
  carmicos: Record<string, string[]>;
  licoes_carmicas: number[];
  ocorrencias: Record<string, number>;
  realizacoes: NumerologyGradePinnacle[];
  desafios: number[];
  progressao: NumerologyGradeYear[];
  maturidade: number;
  base: number[];
  ano_atual: number;
}

export interface NumerologyReport {
  nome: string;
  data_nascimento: string;
  idade: number;
  metodo: string;
  nota_metodo?: { texto: string; fonte: NumerologyReportSource };
  aviso: string;
  capa: { destaques: NumerologyReportHighlight[] };
  fonte: { obra: string; autor: string; edicao: string; natureza: string };
  grade?: NumerologyGrade;
  /** Obras citadas fora das seções (dívidas cármicas). */
  obras_extras?: Array<{ obra: string; autor: string }>;
  mapa: { ciclos: NumerologyReportCycle[]; realizacoes: NumerologyReportCycle[]; desafios: NumerologyReportCycle[] } & Record<string, unknown>;
  secoes: NumerologyReportSection[];
}

export interface NumerologyStoryPart {
  id: string;
  titulo: string;
  /** O que a parte veio mostrar (frase fixa). */
  proposito?: string;
  /** Seção do relatório depois da qual a parte aparece. */
  secao: string;
  estado: 'pronta' | 'desatualizada' | 'ausente';
  texto?: string;
  descartados?: number;
  verificado_por_jev?: boolean;
  fontes?: Array<{ id: string; citacao: string; obra: string }>;
  gerado_por?: string | null;
}

export interface NumerologyStory {
  partes: NumerologyStoryPart[];
  completa: boolean;
}

export interface NumerologyKarmicDebtBlock {
  titulo: string;
  texto: string;
  fonte: { obra: string; autor: string; paginas: string };
}

export interface NumerologyKarmicDebt {
  numero: number;
  fracao: string;
  tema: string;
  origens: string[];
  blocos: NumerologyKarmicDebtBlock[];
  estado: 'pronta' | 'desatualizada' | 'ausente';
  texto?: string;
  descartados?: number;
  verificado_por_jev?: boolean;
  fontes?: Array<{ id: string; citacao: string; obra: string }>;
  gerado_por?: string | null;
}

export interface NumerologyKarmicDebts {
  conceito: NumerologyKarmicDebtBlock;
  dividas: NumerologyKarmicDebt[];
}
