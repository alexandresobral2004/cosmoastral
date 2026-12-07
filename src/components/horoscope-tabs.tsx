import Link from 'next/link';
import { PERIODOS, type Periodo } from '@/lib/horoscope';

// Base sem cor: a aba ativa define a sua própria, para não haver duas classes de cor no mesmo link
const ABA = 'inline-flex min-h-11 items-center rounded-full border px-5 font-semibold no-underline';
const NORMAL = `${ABA} border-white/[.14] text-lilas-claro hover:border-laranja hover:text-white focus-visible:border-laranja focus-visible:text-white`;
const ATIVA = `${ABA} border-laranja bg-laranja text-roxo-noite`;

/** Abas Diário / Semanal / Mensal (servidor, sem JavaScript). */
export function HoroscopeTabs({ atual, signo }: { atual: Periodo; signo?: string }) {
  return (
    <nav className="my-3.5 mb-[22px] flex flex-wrap justify-center gap-2" aria-label="Período do horóscopo">
      {(Object.keys(PERIODOS) as Periodo[]).map((p) => (
        <Link key={p} href={`/blog/horoscopo/${p}${signo ? `/${signo}` : ''}`} aria-current={p === atual ? 'page' : undefined}
          className={p === atual ? ATIVA : NORMAL}>{PERIODOS[p].label}</Link>
      ))}
    </nav>
  );
}
