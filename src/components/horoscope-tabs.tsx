import Link from 'next/link';
import { PERIODOS, type Periodo } from '@/lib/horoscope';

/** Abas Diário / Semanal / Mensal (servidor, sem JavaScript). */
export function HoroscopeTabs({ atual, signo }: { atual: Periodo; signo?: string }) {
  return (
    <nav className="hs-tabs" aria-label="Período do horóscopo">
      {(Object.keys(PERIODOS) as Periodo[]).map((p) => (
        <Link key={p} href={`/blog/horoscopo/${p}${signo ? `/${signo}` : ''}`} aria-current={p === atual ? 'page' : undefined}
          className={p === atual ? 'hs-tab hs-tab-on' : 'hs-tab'}>{PERIODOS[p].label}</Link>
      ))}
    </nav>
  );
}
