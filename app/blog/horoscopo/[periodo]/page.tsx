import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { BlogSidebar } from '@/components/blog-sidebar';
import { HoroscopeTabs } from '@/components/horoscope-tabs';
import { ehPeriodo, getHoroscopoLista, PERIODOS, SIGNOS, urlHoroscopo } from '@/lib/horoscope';
import '@/styles/blog.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

export function generateMetadata({ params }: { params: { periodo: string } }): Metadata {
  if (!ehPeriodo(params.periodo)) return { title: 'Horóscopo', robots: { index: false } };
  const p = PERIODOS[params.periodo];
  return {
    title: `${p.titulo}: os 12 signos`, description: p.descricao,
    alternates: { canonical: urlHoroscopo(params.periodo) },
    openGraph: { images: DEFAULT_OG_IMAGES, title: p.titulo, description: p.descricao, url: urlHoroscopo(params.periodo), type: 'website', locale: 'pt_BR' },
  };
}

export default async function HoroscopoPeriodoPage({ params }: { params: { periodo: string } }) {
  if (!ehPeriodo(params.periodo)) notFound();
  const periodo = params.periodo;
  const info = PERIODOS[periodo];
  const lista = await getHoroscopoLista(periodo);
  const resumo = new Map((lista?.signs ?? []).map((s) => [s.sign, s.summary]));
  return (
    <div className="blog-page">
      <div className="blog-shell">
        <BlogSidebar horoscopoAberto />
        <main className="blog">
          <header className="hs-head">
            <p className="blog-eyebrow">Horóscopo {info.label.toLowerCase()}</p>
            <h1 className="blog-title">{info.titulo}</h1>
            {lista?.label && <p className="blog-meta">Edição: {lista.label}</p>}
          </header>
          <HoroscopeTabs atual={periodo} />
          {resumo.size === 0 ? (
            <p className="blog-note blog-empty" role="status">☽ O {info.titulo.toLowerCase()} ainda não foi publicado. Volte em breve.</p>
          ) : (
            <div className="hs-grid">
              {SIGNOS.filter((s) => resumo.has(s.slug)).map((s) => (
                <Link key={s.slug} href={`/blog/horoscopo/${periodo}/${s.slug}`} className="hs-card">
                  <span className="hs-glyph" aria-hidden="true">{s.glifo}</span>
                  <h2>{s.nome}</h2>
                  <p>{resumo.get(s.slug)}</p>
                  <span className="blog-more">Ler o horóscopo ✦</span>
                </Link>
              ))}
            </div>
          )}
          <p className="blog-note">Astrologia é uma tradição simbólica de autoconhecimento: o texto fala de tendências, não de certezas, e não substitui orientação médica, jurídica ou financeira.</p>
        </main>
      </div>
    </div>
  );
}
