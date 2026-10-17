import { SITE } from '@/lib/blog';

export type Periodo = 'diario' | 'semanal' | 'mensal';

export const PERIODOS: Record<Periodo, { label: string; titulo: string; descricao: string; quando: string }> = {
  diario: { label: 'Diário', titulo: 'Horóscopo do dia', quando: 'hoje',
    descricao: 'Amor, trabalho, emoções, futuro e família para o seu signo hoje, calculados com as posições reais dos astros.' },
  semanal: { label: 'Semanal', titulo: 'Horóscopo da semana', quando: 'nesta semana',
    descricao: 'O que a semana pede do seu signo no amor, no trabalho, nas emoções, no futuro e na família.' },
  mensal: { label: 'Mensal', titulo: 'Horóscopo do mês', quando: 'neste mês',
    descricao: 'As tendências do mês para o seu signo no amor, no trabalho, nas emoções, no futuro e na família.' },
};

// ︎ força o símbolo em texto (dourado, via CSS) em vez do emoji colorido do sistema
export const SIGNOS: Array<{ slug: string; nome: string; glifo: string }> = [
  ['aries', 'Áries', '♈'], ['touro', 'Touro', '♉'], ['gemeos', 'Gêmeos', '♊'], ['cancer', 'Câncer', '♋'],
  ['leao', 'Leão', '♌'], ['virgem', 'Virgem', '♍'], ['libra', 'Libra', '♎'], ['escorpiao', 'Escorpião', '♏'],
  ['sagitario', 'Sagitário', '♐'], ['capricornio', 'Capricórnio', '♑'], ['aquario', 'Aquário', '♒'], ['peixes', 'Peixes', '♓'],
].map(([slug, nome, g]) => ({ slug, nome, glifo: `${g}︎` }));

export interface HoroscopoLista { period: string; label: string | null; signs: Array<{ sign: string; name: string; summary: string }> }
export interface HoroscopoSigno {
  sign: string; name: string; period_label: string; summary: string; tip: string;
  areas: Array<{ id: string; title: string; text: string }>; published_at: string | null;
}

// Servidor do Next: fala direto com o backend (mesma regra de lib/blog)
const API = process.env.BACKEND_URL?.replace(/\/$/, '') || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const ehPeriodo = (v: string): v is Periodo => v in PERIODOS;
export const signoPorSlug = (slug: string) => SIGNOS.find((s) => s.slug === slug);
export const urlHoroscopo = (periodo: Periodo, signo?: string) => `${SITE}/blog/horoscopo/${periodo}${signo ? `/${signo}` : ''}`;

export async function getHoroscopoLista(periodo: Periodo): Promise<HoroscopoLista | null> {
  try {
    const res = await fetch(`${API}/api/public/horoscope/${periodo}`, { next: { revalidate: 600 } });
    return res.ok ? ((await res.json()) as HoroscopoLista) : null;
  } catch {
    return null;
  }
}

export async function getHoroscopoSigno(periodo: Periodo, signo: string): Promise<HoroscopoSigno | null> {
  try {
    const res = await fetch(`${API}/api/public/horoscope/${periodo}/${encodeURIComponent(signo)}`, { next: { revalidate: 600 } });
    return res.ok ? ((await res.json()) as HoroscopoSigno) : null;
  } catch {
    return null;
  }
}
