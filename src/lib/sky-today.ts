import { MOON_SIGN } from '@/content/ceu-de-hoje';

export interface SkyPosition {
  planet: string;
  sign: string;
  degree: number;
  retrograde: boolean;
}

export interface Sky {
  date: string;
  positions: SkyPosition[];
  moon: { sign: string | null; phase: string | null };
  void_of_course: { active: boolean; ends_at_utc: string | null };
  aspects: Array<{ a: string; b: string; aspect: string; orb: number }>;
  universal_day: number;
  mercury_retrograde: boolean;
}

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/** Céu do dia vindo do backend. Devolve null se a API estiver fora, sem derrubar a página. */
export async function getSky(): Promise<Sky | null> {
  try {
    const res = await fetch(`${API}/api/public/sky-today`, { next: { revalidate: 1800 } });
    return res.ok ? ((await res.json()) as Sky) : null;
  } catch {
    return null;
  }
}

export interface IscaCeu {
  data: string;
  titulo: string;
  luaTexto: string | null;
  aspecto: string | null;
  planetas: string[];
}

/** Texto curto da isca da landing. Função pura: só transforma o dado do céu. */
export function montarIscaCeu(sky: Sky | null): IscaCeu | null {
  if (!sky) return null;
  const sol = sky.positions.find((p) => p.planet === 'Sol');
  const lua = sky.moon.sign;
  const fase = sky.moon.phase ?? 'Lua';
  const titulo = lua && sol
    ? `${fase} em ${lua} e Sol em ${sol.sign}`
    : 'Céu de hoje';

  const primeiro = sky.aspects[0];
  const aspecto = primeiro
    ? `${primeiro.a} em ${primeiro.aspect} com ${primeiro.b}`
    : null;

  return {
    data: sky.date.split('-').slice(1).reverse().join('/'),
    titulo,
    luaTexto: lua ? MOON_SIGN[lua] ?? null : null,
    aspecto,
    planetas: sky.positions.map(
      (p) => `${p.planet} em ${p.sign}${p.retrograde ? ' (retrógrado)' : ''}`,
    ),
  };
}
