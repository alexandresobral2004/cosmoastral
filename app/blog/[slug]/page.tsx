import { jsonLdHtml } from '@/lib/json-ld';
import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { absoluteImage, fmtDate, getBlogArticle, imageSrc, imageSrcSet, SITE } from '@/lib/blog';
import { BlogSidebar } from '@/components/blog-sidebar';
import { ShareButtons } from '@/components/share-buttons';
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
  const linkBlog = 'no-underline hover:underline focus-visible:rounded focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja';
  return (
    <div className="bg-noite-estrelada relative min-h-screen leading-[1.7] text-lua">
    <div className="mx-auto max-w-[1280px] min-[900px]:grid min-[900px]:grid-cols-[250px_minmax(0,1fr)] min-[900px]:items-start">
    <BlogSidebar />
    <main className="mx-auto min-w-0 max-w-[1040px] px-4 pb-16 pt-5 min-[900px]:pl-6">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="mb-2 text-[13px] text-lilas-suave"><Link href="/" className={`${linkBlog} text-lilas-suave hover:text-dourado-claro`}>CosmoAstral</Link> / <Link href="/blog" className={`${linkBlog} text-lilas-suave hover:text-dourado-claro`}>Blog</Link> / <span>{a.category}</span></nav>
      <article className="mx-auto max-w-[720px]">
        <header className="mb-2 mt-3 text-center">
          <p className="text-[13px] text-lilas-suave"><span className="mr-2 inline-block rounded-full bg-laranja px-2.5 py-0.5 text-xs font-bold uppercase tracking-[.06em] text-roxo-noite">{a.category}</span>{fmtDate(a.published_at)} · Equipe CosmoAstral</p>
          <h1 className="my-2 text-[clamp(28px,5vw,40px)] font-normal leading-[1.15] text-white [font-family:var(--font-serif,Georgia,serif)]">{a.title}</h1>
        </header>
        {a.image_url && <img className="my-[18px] block aspect-[3/2] h-auto w-full rounded-[20px] bg-roxo-capa object-cover shadow-[0_0_0_1px_rgba(255,255,255,.14),0_18px_50px_rgba(255,137,4,.12)]" src={imageSrc(a.image_url) ?? ''} srcSet={imageSrcSet(a.image_url)} sizes="(min-width: 900px) 760px, 100vw" width={1200} height={800} alt={a.image_alt ?? a.title} fetchPriority="high" />}
        <ShareButtons url={url} title={a.title} text={a.description} />
        <p className="my-[22px] border-l-[3px] border-laranja pl-4 text-[20px] italic leading-[1.6] text-dourado-claro [font-family:var(--font-serif,Georgia,serif)]">{a.summary}</p>
        {a.sections.map((s, si) => (
          <section key={s.titulo}>
            <h2 className="mb-2.5 mt-9 text-2xl font-normal leading-normal text-white [font-family:var(--font-serif,Georgia,serif)] before:mr-2.5 before:align-middle before:text-[.6em] before:text-laranja before:content-['✦']">{s.titulo}</h2>
            {s.paragrafos.map((p, i) => (
              <p key={i} className={`mb-[1em] text-[18px] text-lilas-claro${si === 0 && i === 0 ? " first-letter:float-left first-letter:pr-2.5 first-letter:pt-1.5 first-letter:text-[3.6em] first-letter:leading-[.9] first-letter:text-laranja first-letter:[font-family:var(--font-serif,Georgia,serif)]" : ''}`}>{p}</p>
            ))}
            {s.lista && s.lista.length > 0 && <ul className="pl-[1.2em] text-[17px] text-lilas-claro">{s.lista.map((item, i) => <li key={i} className="marker:text-laranja">{item}</li>)}</ul>}
          </section>
        ))}
        {a.origin && (
          <aside className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-sm text-lilas-claro">
            Este texto é uma leitura da Equipe CosmoAstral sobre uma matéria de {a.origin.veiculo}. Para o conteúdo completo,
            veja <a href={a.origin.url} rel="noopener noreferrer nofollow" target="_blank" className={`${linkBlog} text-dourado-claro`}>a matéria original</a>.
          </aside>
        )}
        {a.sources.length > 0 && !a.origin && (
          <ul className="text-sm text-lilas-claro">{a.sources.map((s) => <li key={s.url}><a href={s.url} className={`${linkBlog} text-dourado-claro`}>{s.titulo}</a></li>)}</ul>
        )}
        <p className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-sm text-lilas-claro">Astrologia e numerologia são tradições simbólicas de autoconhecimento. Elas não preveem fatos nem substituem orientação médica, jurídica ou financeira.</p>
        <ShareButtons url={url} title={a.title} text={a.description} />
        <Link href="/blog/mapa-astral-gratis" className="mx-auto mt-7 block w-fit min-h-12 rounded-[14px] bg-laranja px-7 font-bold leading-12 text-roxo-noite no-underline hover:brightness-[1.08] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja">Receber meu mini mapa astral grátis por e-mail</Link>
      </article>
    </main>
    </div>
    </div>
  );
}
