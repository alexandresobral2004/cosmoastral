import Link from 'next/link';
import { fmtDate, getBlogList, imageSrc } from '@/lib/blog';
import '../styles/blog-highlight.css';

/** Chamada do blog na página inicial (servidor): os 3 artigos mais recentes, ou só o convite se ainda não há. */
export async function BlogHighlight() {
  const articles = (await getBlogList()).slice(0, 3);
  return (
    <section className="bh" aria-labelledby="bh-title">
      <div className="bh-inner">
        <div className="bh-head">
          <p className="bh-eyebrow">Blog CosmoAstral</p>
          <h2 id="bh-title">Astrologia para o seu dia a dia</h2>
          <p className="bh-sub">
            Artigos simples e práticos sobre amor, família, trabalho e bem-estar, com o céu da semana, a Lua e a numerologia explicados com calma.
          </p>
        </div>
        {articles.length > 0 && (
          <div className="bh-grid">
            {articles.map((a) => (
              <Link key={a.slug} href={`/blog/${a.slug}`} className="bh-card">
                {a.image_url && <img className="bh-cover" src={imageSrc(a.image_url) ?? ''} alt={a.image_alt ?? a.title} loading="lazy" />}
                <div className="bh-body">
                  <span className="bh-meta">{a.category} · {fmtDate(a.published_at)}</span>
                  <h3>{a.title}</h3>
                  <p>{a.description}</p>
                </div>
              </Link>
            ))}
          </div>
        )}
        <Link href="/blog" className="bh-cta">
          {articles.length > 0 ? 'Ver todos os artigos' : 'Conhecer o blog'}
        </Link>
      </div>
    </section>
  );
}
