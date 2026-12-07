import Link from 'next/link';
import { fmtDate, getBlogList, imageSrc, imageSrcSet } from '@/lib/blog';

/** Chamada do blog na página inicial (servidor): os 3 artigos mais recentes, ou só o convite se ainda não há. */
export async function BlogHighlight() {
  const articles = (await getBlogList()).slice(0, 3);
  return (
    <section className="bg-[linear-gradient(170deg,var(--color-roxo-fundo),var(--color-roxo-noite))] px-4 py-12 text-lua" aria-labelledby="bh-title">
      <div className="mx-auto max-w-[1100px]">
        <div className="mx-auto mb-7 max-w-[640px] text-center">
          <p className="m-0 mb-1.5 text-[13px] font-bold uppercase tracking-[.08em] text-laranja">Blog CosmoAstral</p>
          <h2 id="bh-title" className="m-0 mb-2 text-[28px] font-normal leading-[1.2] [font-family:var(--font-serif,Georgia,serif)]">Astrologia para o seu dia a dia</h2>
          <p className="m-0 leading-[1.6] text-lilas-claro">
            Artigos simples e práticos sobre amor, família, trabalho e bem-estar, com o céu da semana, a Lua e a numerologia explicados com calma.
          </p>
        </div>
        {articles.length > 0 && (
          <div className="grid grid-cols-1 gap-4 min-[760px]:grid-cols-3">
            {articles.map((a, i) => (
              <Link key={a.slug} href={`/blog/${a.slug}`}
                className="flex flex-col overflow-hidden rounded-2xl border border-white/[.14] bg-white/[.06] no-underline [color:inherit] transition-[transform,border-color] duration-150 hover:-translate-y-0.5 hover:border-laranja focus-visible:-translate-y-0.5 focus-visible:border-laranja focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja">
                {a.image_url && (
                  <img className="block aspect-[3/2] w-full bg-roxo-capa object-cover" src={imageSrc(a.image_url) ?? ''} srcSet={imageSrcSet(a.image_url)} sizes="(min-width: 900px) 360px, 100vw"
                    width={1200} height={800} alt={a.image_alt ?? a.title}
                    loading={i === 0 ? 'eager' : 'lazy'} fetchPriority={i === 0 ? 'high' : undefined} />
                )}
                <div className="px-4 pb-4 pt-3">
                  <span className="text-xs text-lilas-suave">{a.category} · {fmtDate(a.published_at)}</span>
                  <h3 className="mb-1.5 mt-1 text-lg font-semibold leading-[1.3]">{a.title}</h3>
                  <p className="m-0 text-sm leading-normal text-lilas-claro">{a.description}</p>
                </div>
              </Link>
            ))}
          </div>
        )}
        <Link href="/blog"
          className="mx-auto mt-7 block w-fit min-h-12 rounded-[14px] bg-laranja px-7 font-bold leading-12 text-roxo-noite no-underline hover:brightness-[1.08] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white">
          {articles.length > 0 ? 'Ver todos os artigos' : 'Conhecer o blog'}
        </Link>
      </div>
    </section>
  );
}
