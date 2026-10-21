import type { Metadata } from 'next';
import Link from 'next/link';
import { BlogSidebar } from '@/components/blog-sidebar';
import { fmtDate, getBlogList, imageSrc, imageSrcSet, SITE } from '@/lib/blog';
import '@/styles/blog.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Blog de astrologia e numerologia',
  description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia, com cálculos reais e fontes de referência.',
  alternates: { canonical: `${SITE}/blog` },
  openGraph: { images: DEFAULT_OG_IMAGES, title: 'Blog CosmoAstral', description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia.', url: `${SITE}/blog`, type: 'website', locale: 'pt_BR' },
};

// \uFE0E força o símbolo em texto (dourado, via CSS) em vez do emoji colorido do sistema
const SIGNOS = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓'].map((g) => `${g}\uFE0E`);

export default async function BlogPage() {
  const articles = await getBlogList();
  return (
    <div className="blog-page">
      <header className="blog-top">
        <ul className="blog-glyphs" aria-hidden="true">{SIGNOS.map((g) => <li key={g}>{g}</li>)}</ul>
        <p className="blog-eyebrow">Blog CosmoAstral</p>
        <h1 className="blog-title">Astrologia e numerologia revelados de forma simples e orientada</h1>
      </header>
      <div className="blog-shell blog-shell-list">
        <BlogSidebar />
        <main className="blog">
          {articles.length === 0 ? (
            <p className="blog-note blog-empty" role="status">☽ Os primeiros artigos estão sendo preparados. Volte em breve.</p>
          ) : (
            <div className="blog-grid">
              {articles.map((a, i) => (
                <Link key={a.slug} href={`/blog/${a.slug}`} className={i === 0 ? 'blog-card blog-card-featured' : 'blog-card'}>
                  {a.image_url && <img className="blog-cover" src={imageSrc(a.image_url) ?? ''} srcSet={imageSrcSet(a.image_url)} sizes={i === 0 ? '(min-width: 900px) 760px, 100vw' : '(min-width: 900px) 360px, 100vw'} width={1200} height={800} alt={a.image_alt ?? a.title} loading={i === 0 ? 'eager' : 'lazy'} fetchPriority={i === 0 ? 'high' : undefined} />}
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
