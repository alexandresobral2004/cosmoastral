import Link from 'next/link';

const HOROSCOPO = [
  { href: '/blog/horoscopo/diario', label: 'Diário' },
  { href: '/blog/horoscopo/semanal', label: 'Semanal' },
  { href: '/blog/horoscopo/mensal', label: 'Mensal' },
];

const LINK = 'flex min-h-11 cursor-pointer list-none items-center gap-2.5 rounded-xl px-3.5 font-semibold text-lua no-underline hover:bg-laranja/[.16] focus-visible:bg-laranja/[.16]';
const GLYPH = 'w-[1.2em] text-center text-laranja';

/** Menu lateral do blog (servidor, sem JavaScript): o submenu do horóscopo usa <details>. `listagem` zera o topo, como na página de artigos. */
export function BlogSidebar({ horoscopoAberto = false, listagem = false }: { horoscopoAberto?: boolean; listagem?: boolean }) {
  const topo = listagem ? 'pt-0 min-[900px]:pt-0' : 'pt-5 min-[900px]:pt-7';
  return (
    <aside className={`px-4 pb-0 min-[900px]:sticky min-[900px]:top-4 min-[900px]:pl-4 min-[900px]:pr-0 ${topo}`}>
      <nav aria-label="Menu do blog">
        <ul className="m-0 flex list-none flex-col gap-1.5 rounded-[18px] border border-white/[.14] bg-white/[.06] p-2.5 backdrop-blur-[6px]">
          <li>
            <Link href="/blog" className={LINK}>
              <span className={GLYPH} aria-hidden="true">⌂&#xFE0E;</span>Home
            </Link>
          </li>
          <li>
            <Link href="/blog/mapa-astral-gratis" className={LINK}>
              <span className={GLYPH} aria-hidden="true">✦</span>Mapa Astral
            </Link>
          </li>
          <li>
            <details className="group" open={horoscopoAberto}>
              <summary className={`${LINK} [&::-webkit-details-marker]:hidden after:ml-auto after:text-lilas-suave after:transition-transform after:duration-200 after:content-['›'] group-open:after:rotate-90`}>
                <span className={GLYPH} aria-hidden="true">☉&#xFE0E;</span>Horóscopo
              </summary>
              <ul className="m-0 ml-6 mb-1.5 mt-0.5 list-none border-l border-white/[.14] p-0 pl-3">
                {HOROSCOPO.map((i) => (
                  <li key={i.href}><Link href={i.href} className="flex min-h-10 items-center rounded-[10px] px-3 text-lilas-claro no-underline hover:bg-laranja/[.16] hover:text-white focus-visible:bg-laranja/[.16] focus-visible:text-white">{i.label}</Link></li>
                ))}
              </ul>
            </details>
          </li>
          <li>
            <Link href="/guia-astrologia" className={LINK}>
              <span className={GLYPH} aria-hidden="true">☽&#xFE0E;</span>Guia de Astrologia
            </Link>
          </li>
          <li>
            <Link href="/blog/numerologia-gratis" className={LINK}>
              <span className={GLYPH} aria-hidden="true">✶</span>Mapa Numerológico
            </Link>
          </li>
        </ul>
      </nav>
    </aside>
  );
}
