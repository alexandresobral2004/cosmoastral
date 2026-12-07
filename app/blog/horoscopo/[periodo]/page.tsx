import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { BlogSidebar } from '@/components/blog-sidebar';
import { HoroscopeTabs } from '@/components/horoscope-tabs';
import { ehPeriodo, getHoroscopoLista, PERIODOS, SIGNOS, urlHoroscopo } from '@/lib/horoscope';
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
    <div className="bg-noite-estrelada relative min-h-screen leading-[1.7] text-lua">
      <div className="mx-auto max-w-[1280px] min-[900px]:grid min-[900px]:grid-cols-[250px_minmax(0,1fr)] min-[900px]:items-start">
        <BlogSidebar horoscopoAberto />
        <main className="mx-auto min-w-0 max-w-[1040px] px-4 pb-16 pt-5 min-[900px]:pl-6">
          <header className="mb-1 mt-2 text-center">
            <p className="mb-1.5 mt-0 text-[13px] font-bold uppercase tracking-[.12em] text-laranja">Horóscopo {info.label.toLowerCase()}</p>
            <h1 className="my-2 text-[clamp(28px,5vw,40px)] font-normal leading-[1.15] text-white [font-family:var(--font-serif,Georgia,serif)]">{info.titulo}</h1>
            {lista?.label && <p className="text-[13px] text-lilas-suave">Edição: {lista.label}</p>}
          </header>
          <HoroscopeTabs atual={periodo} />
          {resumo.size === 0 ? (
            <p role="status" className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-center text-[17px] text-lilas-claro">☽ O {info.titulo.toLowerCase()} ainda não foi publicado. Volte em breve.</p>
          ) : (
            <div className="grid grid-cols-1 gap-4 min-[640px]:grid-cols-2 min-[1100px]:grid-cols-3">
              {SIGNOS.filter((s) => resumo.has(s.slug)).map((s) => (
                <Link key={s.slug} href={`/blog/horoscopo/${periodo}/${s.slug}`} className="flex flex-col gap-1.5 rounded-[18px] border border-white/[.14] bg-white/[.06] px-5 py-[18px] [color:inherit] no-underline transition-[transform,border-color] duration-[.18s] hover:-translate-y-[3px] hover:border-laranja focus-visible:-translate-y-[3px] focus-visible:border-laranja focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja">
                  <span className="text-[30px] leading-none text-laranja" aria-hidden="true">{s.glifo}</span>
                  <h2 className="m-0 text-[22px] font-normal text-white [font-family:var(--font-serif,Georgia,serif)]">{s.nome}</h2>
                  <p className="m-0 text-[15px] text-lilas-claro">{resumo.get(s.slug)}</p>
                  <span className="mt-2 text-sm font-bold text-dourado-claro">Ler o horóscopo ✦</span>
                </Link>
              ))}
            </div>
          )}
          <p className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-sm text-lilas-claro">Astrologia é uma tradição simbólica de autoconhecimento: o texto fala de tendências, não de certezas, e não substitui orientação médica, jurídica ou financeira.</p>
        </main>
      </div>
    </div>
  );
}
