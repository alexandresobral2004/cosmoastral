export interface MoonCalendar {
  generated_at: string;
  current_sign: string;
  phases: Array<{ phase: string; at: string; moon_sign: string }>;
  passages: Array<{ sign: string; enter: string | null; leave: string | null }>;
}

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function getMoonCalendar(): Promise<MoonCalendar | null> {
  try {
    const res = await fetch(`${API}/api/public/moon-calendar`, { next: { revalidate: 3600 } });
    return res.ok ? ((await res.json()) as MoonCalendar) : null;
  } catch {
    return null;
  }
}

/** Formata um instante ISO (já em horário de Brasília) como «sex, 16/10 às 18h30». */
export const fmtInstant = (iso: string): string => {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(iso);
  if (!m) return iso;
  const date = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  const wd = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'][date.getDay()];
  const time = m[5] === '00' ? `${Number(m[4])}h` : `${Number(m[4])}h${m[5]}`;
  return `${wd}, ${m[3]}/${m[2]} às ${time}`;
};
