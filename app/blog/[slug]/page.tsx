import { jsonLdHtml } from '@/lib/json-ld';
import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { absoluteImage, fmtDate, getBlogArticle, imageSrc, imageSrcSet, SITE } from '@/lib/blog';
import { BlogSidebar } from '@/components/blog-sidebar';
import { ShareButtons } from '@/components/share-buttons';
import '@/styles/blog.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

type Props = { params: { slug: string } };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const a = await getBlogArticle(params.slug);
  if (!a) return { title: 'Artigo não encontrado', robots: { index: false } };
  const url = `${SITE}/blog/${a.slug}`;
  return {
    title: a.title,
    description: a.description,
    alternates: { canonical: url },
    openGraph: { title: a.title, description: a.description, url, type: 'article', locale: 'pt_BR',
      publishedTime: a.published_at ?? undefined, siteName: 'CosmoAstral',
      images: a.image_url ? [{ url: absoluteImage(a.image_url) as string, alt: a.image_alt ?? a.title }] : DEFAULT_OG_IMAGES },
    twitter: { card: a.image_url ? 'summary_large_image' : 'summary', title: a.title, description: a.description,
      images: a.image_url ? [absoluteImage(a.image_url) as string] : undefined },
  };
}

export default async function ArticlePage({ params }: Props) {
  const a = await getBlogArticle(params.slug);
  if (!a) notFound();
  const url = `${SITE}/blog/${a.slug}`;
  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'BreadcrumbList', itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
        { '@type': 'ListItem', position: 2, name: 'Blog', item: `${SITE}/blog` },
        { '@type': 'ListItem', position: 3, name: a.title, item: url } ] },
      { '@type': 'Article', headline: a.title, description: a.description, datePublished: a.published_at,
        mainEntityOfPage: url, inLanguage: 'pt-BR', image: a.image_url ? [absoluteImage(a.image_url)] : undefined,
        author: { '@type': 'Organization', name: 'Equipe CosmoAstral' },
        publisher: { '@type': 'Organization', name: 'CosmoAstral', url: SITE },
        citation: a.origin ? [a.origin.url] : undefined },
    ],
  };
  return (
    <div className="blog-page">
    <div className="blog-shell">
    <BlogSidebar />
    <main className="blog">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="blog-crumb"><Link href="/">CosmoAstral</Link> / <Link href="/blog">Blog</Link> / <span>{a.category}</span></nav>
      <article className="blog-article">
        <header>
          <p className="blog-meta"><span className="blog-chip">{a.category}</span>{fmtDate(a.published_at)} · Equipe CosmoAstral</p>
          <h1>{a.title}</h1>
        </header>
        {a.image_url && <img className="blog-cover" src={imageSrc(a.image_url) ?? ''} srcSet={imageSrcSet(a.image_url)} sizes="(min-width: 900px) 760px, 100vw" width={1200} height={800} alt={a.image_alt ?? a.title} fetchPriority="high" />}
        <ShareButtons url={url} title={a.title} text={a.description} />
        <p className="blog-summary">{a.summary}</p>
        {a.sections.map((s) => (
          <section key={s.titulo}>
            <h2>{s.titulo}</h2>
            {s.paragrafos.map((p, i) => <p key={i}>{p}</p>)}
            {s.lista && s.lista.length > 0 && <ul>{s.lista.map((item, i) => <li key={i}>{item}</li>)}</ul>}
          </section>
        ))}
        {a.origin && (
          <aside className="blog-note">
            Este texto é uma leitura da Equipe CosmoAstral sobre uma matéria de {a.origin.veiculo}. Para o conteúdo completo,
            veja <a href={a.origin.url} rel="noopener noreferrer nofollow" target="_blank">a matéria original</a>.
          </aside>
        )}
        {a.sources.length > 0 && !a.origin && (
          <ul className="blog-sources">{a.sources.map((s) => <li key={s.url}><a href={s.url}>{s.titulo}</a></li>)}</ul>
        )}
        <p className="blog-note">Astrologia e numerologia são tradições simbólicas de autoconhecimento. Elas não preveem fatos nem substituem orientação médica, jurídica ou financeira.</p>
        <ShareButtons url={url} title={a.title} text={a.description} />
        <Link href="/blog/mapa-astral-gratis" className="blog-cta">Receber meu mini mapa astral grátis por e-mail</Link>
      </article>
    </main>
    </div>
    </div>
  );
}
