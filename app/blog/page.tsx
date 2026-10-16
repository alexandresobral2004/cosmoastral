import type { Metadata } from 'next';
import Link from 'next/link';
import { fmtDate, getBlogList, imageSrc, SITE } from '@/lib/blog';
import '@/styles/blog.css';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Blog de astrologia e numerologia | CosmoAstral',
  description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia, com cálculos reais e fontes de referência.',
  alternates: { canonical: `${SITE}/blog` },
  openGraph: { title: 'Blog CosmoAstral', url: `${SITE}/blog`, type: 'website', locale: 'pt_BR' },
};

export default async function BlogPage() {
  const articles = await getBlogList();
  return (
    <main className="blog">
      <nav aria-label="Navegação estrutural" className="blog-crumb"><Link href="/">CosmoAstral</Link> / <span>Blog</span></nav>
      <h1>Blog do CosmoAstral</h1>
      <p>Astrologia e numerologia explicadas com calma: o céu da semana, a Lua, os trânsitos e o que as fontes de referência estão noticiando.</p>
      {articles.length === 0 ? (
        <p className="blog-note" role="status">Os primeiros artigos estão sendo preparados. Volte em breve.</p>
      ) : (
        <div className="blog-grid">
          {articles.map((a) => (
            <Link key={a.slug} href={`/blog/${a.slug}`} className="blog-card">
              {a.image_url && <img className="blog-cover" src={imageSrc(a.image_url) ?? ''} alt={a.image_alt ?? a.title} loading="lazy" />}
              <div>
                <span className="blog-meta">{a.category} · {fmtDate(a.published_at)}</span>
                <h2>{a.title}</h2>
                <p>{a.description}</p>
              </div>
            </Link>
          ))}
        </div>
      )}
    </main>
  );
}
