import type { Metadata } from 'next';
import Link from 'next/link';
import { AVISO, INDICE, SITE } from '@/lib/guia-astrologia';
import '@/styles/ceu-de-hoje.css';
import '@/styles/guia-astrologia.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

const TITLE = 'Guia de astrologia: ascendente, casas e planetas';
const DESCRIPTION = 'Entenda o seu ascendente, as 12 casas e o que cada planeta significa em cada casa, com resumos em português e as fontes citadas.';

export const metadata: Metadata = {
  title: TITLE,
  description: DESCRIPTION,
  alternates: { canonical: `${SITE}/guia-astrologia` },
  openGraph: { images: DEFAULT_OG_IMAGES, title: TITLE, description: DESCRIPTION, url: `${SITE}/guia-astrologia`, type: 'website', locale: 'pt_BR' },
};

export default function GuiaAstrologiaIndice() {
  return (
    <main className="ceu guia">
      <nav aria-label="Navegação estrutural" className="ceu-crumb">
        <Link href="/">CosmoAstral</Link> / <span>Guia de astrologia</span>
      </nav>
      <header className="ceu-head">
        <h1>Guia de astrologia</h1>
        <p>Explicações simples sobre o seu mapa astral, sempre com a fonte: o que dizem autores como Joanna Martine Woolfolk e o Cafe Astrology.</p>
        <Link href="/login" className="ceu-cta">Ver o meu mapa astral</Link>
      </header>

      <section aria-labelledby="ascendente">
        <h2 id="ascendente">Ascendente: a primeira impressão</h2>
        <p className="guia-lista">
          {INDICE.ascendente.map((l, i) => <span key={l.href}>{i > 0 ? ' · ' : ''}<Link href={l.href}>{l.label}</Link></span>)}
        </p>
      </section>

      <section aria-labelledby="casas">
        <h2 id="casas">As 12 casas</h2>
        <p className="guia-lista">
          {INDICE.casas.map((l, i) => <span key={l.href}>{i > 0 ? ' · ' : ''}<Link href={l.href}>{l.label}</Link></span>)}
        </p>
      </section>

      <section aria-labelledby="planetas">
        <h2 id="planetas">Planetas nas casas</h2>
        <p>Escolha o planeta e a casa em que ele está no seu mapa.</p>
        {INDICE.planetas.map((p) => (
          <p key={p.slug} className="guia-lista">
            <b>{p.nome}:</b>{' '}
            {Array.from({ length: 12 }, (_, i) => (
              <span key={i}>{i > 0 ? ' · ' : ''}<Link href={`/guia-astrologia/${p.slug}-na-casa-${i + 1}`}>{i + 1}</Link></span>
            ))}
          </p>
        ))}
      </section>

      <section aria-labelledby="conceitos">
        <h2 id="conceitos">Conceitos para ler o mapa</h2>
        <ul className="ceu-list">
          {INDICE.conceitos.map((l) => <li key={l.href}><Link href={l.href}>{l.label}</Link></li>)}
        </ul>
      </section>
      <p className="ceu-note">{AVISO}</p>
    </main>
  );
}
