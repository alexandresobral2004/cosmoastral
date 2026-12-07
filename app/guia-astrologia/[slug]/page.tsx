import { jsonLdHtml } from '@/lib/json-ld';
import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { AVISO, SITE, getGuia, listSlugs } from '@/lib/guia-astrologia';
import '@/styles/ceu-de-hoje.css';
import '@/styles/guia-astrologia.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamicParams = false;

type Props = { params: { slug: string } };

export function generateStaticParams() {
  return listSlugs().map((slug) => ({ slug }));
}

export function generateMetadata({ params }: Props): Metadata {
  const g = getGuia(params.slug);
  if (!g) return { title: 'Página não encontrada', robots: { index: false } };
  const url = `${SITE}/guia-astrologia/${g.slug}`;
  return {
    // O Google corta títulos perto de 60 caracteres: nos longos, o nome da marca sai
    title: g.titulo.length > 46 ? { absolute: g.titulo } : g.titulo,
    description: g.descricao,
    alternates: { canonical: url },
    openGraph: { images: DEFAULT_OG_IMAGES, title: g.titulo, description: g.descricao, url, type: 'article', locale: 'pt_BR' },
  };
}

export default function GuiaAstrologiaPage({ params }: Props) {
  const g = getGuia(params.slug);
  if (!g) notFound();
  const url = `${SITE}/guia-astrologia/${g.slug}`;
  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
      { '@type': 'ListItem', position: 2, name: 'Guia de astrologia', item: `${SITE}/guia-astrologia` },
      { '@type': 'ListItem', position: 3, name: g.h1, item: url },
    ],
  };

  return (
    <main className="ceu guia">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="ceu-crumb">
        <Link href="/">CosmoAstral</Link> / <Link href="/guia-astrologia">Guia de astrologia</Link> / <span>{g.h1}</span>
      </nav>
      <header className="ceu-head">
        <h1>{g.h1}</h1>
        <p>{g.lead}</p>
        <Link href="/login" className="ceu-cta">Ver o meu mapa astral</Link>
      </header>

      {g.blocos.map((b, i) => (
        <section key={b.titulo} aria-labelledby={`h-${i}`}>
          <h2 id={`h-${i}`}>{b.titulo}</h2>
          {b.itens.map((it) => (
            <div key={`${it.quem}-${it.obra}-${it.pagina ?? ''}`} className="guia-fonte">
              <p>{it.resumo}</p>
              <blockquote lang="en">&ldquo;{it.citacao}&rdquo;</blockquote>
              <p className="guia-cite">
                Fonte: {it.quem}, <em>{it.obra}</em>
                {it.pagina ? `, ${it.pagina}` : ''}
                {it.url && (
                  <>
                    {' · '}
                    <a href={it.url} target="_blank" rel="noopener noreferrer">ver a página original</a>
                  </>
                )}
              </p>
            </div>
          ))}
        </section>
      ))}

      <section className="ceu-box">
        <h2>Veja também</h2>
        <p>
          {g.veja.map((l, i) => (
            <span key={l.href}>{i > 0 ? ' · ' : ''}<Link href={l.href}>{l.label}</Link></span>
          ))}
        </p>
        <p><Link href="/guia-astrologia">Todo o guia de astrologia</Link></p>
      </section>
      <p className="ceu-note">{AVISO}</p>
    </main>
  );
}
