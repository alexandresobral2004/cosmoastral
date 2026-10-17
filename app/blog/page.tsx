import type { Metadata } from 'next';
import Link from 'next/link';
import { BlogSidebar } from '@/components/blog-sidebar';
import { fmtDate, getBlogList, imageSrc, SITE } from '@/lib/blog';
import '@/styles/blog.css';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Blog de astrologia e numerologia | CosmoAstral',
  description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia, com cálculos reais e fontes de referência.',
  alternates: { canonical: `${SITE}/blog` },
  openGraph: { title: 'Blog CosmoAstral', url: `${SITE}/blog`, type: 'website', locale: 'pt_BR' },
};

// \uFE0E força o símbolo em texto (dourado, via CSS) em vez do emoji colorido do sistema
const SIGNOS = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓'].map((g) => `${g}\uFE0E`);

export default async function BlogPage({ searchParams }: { searchParams?: { tipo?: string } }) {
  const semanal = searchParams?.tipo === 'semana';
  const todos = await getBlogList();
  const articles = semanal ? todos.filter((a) => a.kind === 'CEU_SEMANA') : todos;
  return (
    <div className="blog-page">
      <header className="blog-top">
        <ul className="blog-glyphs" aria-hidden="true">{SIGNOS.map((g) => <li key={g}>{g}</li>)}</ul>
        <p className="blog-eyebrow">Blog CosmoAstral</p>
        <h1 className="blog-title">Astrologia e numerologia revelados de forma simples e orientada</h1>
      </header>
      <div className="blog-shell blog-shell-list">
        <BlogSidebar horoscopoAberto={semanal} />
        <main className="blog">
          {semanal && <p className="blog-filter">Horóscopo semanal: artigos do céu da semana. <Link href="/blog">Ver todos os artigos</Link></p>}
          {articles.length === 0 ? (
            <p className="blog-note blog-empty" role="status">☽ {semanal ? 'O céu da semana ainda não foi publicado. Volte em breve.' : 'Os primeiros artigos estão sendo preparados. Volte em breve.'}</p>
          ) : (
            <div className="blog-grid">
              {articles.map((a, i) => (
                <Link key={a.slug} href={`/blog/${a.slug}`} className={i === 0 ? 'blog-card blog-card-featured' : 'blog-card'}>
                  {a.image_url && <img className="blog-cover" src={imageSrc(a.image_url) ?? ''} alt={a.image_alt ?? a.title} loading={i === 0 ? 'eager' : 'lazy'} />}
                  <div className="blog-card-body">
                    <span className="blog-meta"><span className="blog-chip">{a.category}</span>{fmtDate(a.published_at)}</span>
                    <h2>{a.title}</h2>
                    <p>{a.description}</p>
                    <span className="blog-more">Ler o artigo ✦</span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
