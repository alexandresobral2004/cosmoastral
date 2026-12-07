import type { Metadata } from 'next';
import Link from 'next/link';
import { BlogSidebar } from '@/components/blog-sidebar';
import { fmtDate, getBlogList, imageSrc, imageSrcSet, SITE } from '@/lib/blog';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Blog de astrologia e numerologia',
  description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia, com cálculos reais e fontes de referência.',
  alternates: { canonical: `${SITE}/blog` },
  openGraph: { images: DEFAULT_OG_IMAGES, title: 'Blog CosmoAstral', description: 'Artigos sobre o céu da semana, a Lua, os trânsitos, o mapa astral e a numerologia.', url: `${SITE}/blog`, type: 'website', locale: 'pt_BR' },
};

// ︎ força o símbolo em texto (dourado, via CSS) em vez do emoji colorido do sistema
const SIGNOS = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓'].map((g) => `${g}︎`);

const SERIF = '[font-family:var(--font-serif,Georgia,serif)]';

export default async function BlogPage() {
  const articles = await getBlogList();
  return (
    <div className="bg-noite-estrelada relative min-h-screen leading-[1.7] text-lua">
      <header className="mx-auto max-w-[1280px] px-4 pb-6 pt-10 text-center">
        <ul className="m-0 mb-3.5 flex list-none flex-wrap justify-center gap-x-3.5 gap-y-1 p-0 text-xl tracking-[2px] text-laranja opacity-85" aria-hidden="true">{SIGNOS.map((g) => <li key={g}>{g}</li>)}</ul>
        <p className="mb-1.5 mt-0 text-[13px] font-bold uppercase tracking-[.12em] text-laranja">Blog CosmoAstral</p>
        <h1 className={`mx-auto my-2 max-w-[860px] text-[clamp(30px,5.5vw,46px)] font-normal leading-[1.15] text-white ${SERIF}`}>Astrologia e numerologia revelados de forma simples e orientada</h1>
      </header>
      <div className="mx-auto max-w-[1280px] min-[900px]:grid min-[900px]:grid-cols-[250px_minmax(0,1fr)] min-[900px]:items-start">
        <BlogSidebar listagem />
        <main className="mx-auto min-w-0 max-w-[1040px] px-4 pb-16 pt-0 min-[900px]:pl-6">
          {articles.length === 0 ? (
            <p role="status" className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-center text-[17px] text-lilas-claro">☽ Os primeiros artigos estão sendo preparados. Volte em breve.</p>
          ) : (
            <div className="mt-2 grid grid-cols-[minmax(0,1fr)] gap-5 min-[700px]:grid-cols-[repeat(2,minmax(0,1fr))] min-[980px]:grid-cols-[repeat(3,minmax(0,1fr))]">
              {articles.map((a, i) => {
                const destaque = i === 0;
                return (
                  <Link key={a.slug} href={`/blog/${a.slug}`}
                    className={`flex flex-col overflow-hidden rounded-[18px] border border-white/[.14] bg-white/[.06] [color:inherit] no-underline transition-[transform,border-color,box-shadow] duration-[.18s] hover:-translate-y-[3px] hover:border-laranja hover:shadow-[0_10px_30px_rgba(255,137,4,.14)] focus-visible:-translate-y-[3px] focus-visible:border-laranja focus-visible:shadow-[0_10px_30px_rgba(255,137,4,.14)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja ${destaque ? 'col-span-full min-[800px]:flex-row' : ''}`}>
                    {a.image_url && <img className={`block aspect-[3/2] h-auto w-full bg-roxo-capa object-cover ${destaque ? 'min-[800px]:aspect-auto min-[800px]:min-h-[340px] min-[800px]:w-[55%]' : ''}`} src={imageSrc(a.image_url) ?? ''} srcSet={imageSrcSet(a.image_url)} sizes={destaque ? '(min-width: 900px) 760px, 100vw' : '(min-width: 900px) 360px, 100vw'} width={1200} height={800} alt={a.image_alt ?? a.title} loading={destaque ? 'eager' : 'lazy'} fetchPriority={destaque ? 'high' : undefined} />}
                    <div className={`flex flex-col gap-1 px-[18px] pb-5 pt-3.5 ${destaque ? 'min-[800px]:w-[45%] min-[800px]:justify-center min-[800px]:p-7' : ''}`}>
                      <span className="text-[13px] text-lilas-suave"><span className="mr-2 inline-block rounded-full bg-laranja px-2.5 py-0.5 text-xs font-bold uppercase tracking-[.06em] text-roxo-noite">{a.category}</span>{fmtDate(a.published_at)}</span>
                      <h2 className={`mb-0.5 mt-1.5 text-[21px] font-normal leading-[1.25] text-white ${SERIF} ${destaque ? 'min-[800px]:text-[30px]' : ''}`}>{a.title}</h2>
                      <p className={`m-0 text-[15px] text-lilas-claro ${destaque ? 'min-[800px]:text-[17px]' : ''}`}>{a.description}</p>
                      <span className="mt-2 text-sm font-bold text-dourado-claro">Ler o artigo ✦</span>
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
