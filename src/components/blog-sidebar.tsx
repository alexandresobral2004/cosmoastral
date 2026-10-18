import Link from 'next/link';

const HOROSCOPO = [
  { href: '/blog/horoscopo/diario', label: 'Diário' },
  { href: '/blog/horoscopo/semanal', label: 'Semanal' },
  { href: '/blog/horoscopo/mensal', label: 'Mensal' },
];

/** Menu lateral do blog (servidor, sem JavaScript): o submenu do horóscopo usa <details>. */
export function BlogSidebar({ horoscopoAberto = false }: { horoscopoAberto?: boolean }) {
  return (
    <aside className="blog-side">
      <nav aria-label="Menu do blog">
        <ul className="blog-side-list">
          <li>
            <Link href="/blog" className="blog-side-link">
              <span className="blog-side-glyph" aria-hidden="true">⌂&#xFE0E;</span>Home
            </Link>
          </li>
          <li>
            <Link href="/blog/mapa-astral-gratis" className="blog-side-link">
              <span className="blog-side-glyph" aria-hidden="true">✦</span>Mapa Astral
            </Link>
          </li>
          <li>
            <details className="blog-side-group" open={horoscopoAberto}>
              <summary className="blog-side-link">
                <span className="blog-side-glyph" aria-hidden="true">☉&#xFE0E;</span>Horóscopo
              </summary>
              <ul className="blog-side-sub">
                {HOROSCOPO.map((i) => (
                  <li key={i.href}><Link href={i.href} className="blog-side-sublink">{i.label}</Link></li>
                ))}
              </ul>
            </details>
          </li>
          <li>
            <Link href="/guia-astrologia" className="blog-side-link">
              <span className="blog-side-glyph" aria-hidden="true">☽&#xFE0E;</span>Guia de Astrologia
            </Link>
          </li>
          <li>
            <Link href="/blog/numerologia-gratis" className="blog-side-link">
              <span className="blog-side-glyph" aria-hidden="true">✶</span>Mapa Numerológico
            </Link>
          </li>
        </ul>
      </nav>
    </aside>
  );
}
