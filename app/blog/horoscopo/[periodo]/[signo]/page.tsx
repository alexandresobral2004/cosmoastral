import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { BlogSidebar } from '@/components/blog-sidebar';
import { HoroscopeTabs } from '@/components/horoscope-tabs';
import { ehPeriodo, getHoroscopoSigno, PERIODOS, signoPorSlug, SIGNOS, urlHoroscopo } from '@/lib/horoscope';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

type Props = { params: { periodo: string; signo: string } };

const fitDescription = (text: string, max = 155) => {
  if (text.length <= max) return text;
  const cut = text.slice(0, max - 1);
  return `${cut.slice(0, cut.lastIndexOf(' '))}…`;
};

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const signo = signoPorSlug(params.signo);
  if (!ehPeriodo(params.periodo) || !signo) return { title: 'Horóscopo', robots: { index: false } };
  const p = PERIODOS[params.periodo];
  const h = await getHoroscopoSigno(params.periodo, params.signo);
  const title = `${p.titulo} de ${signo.nome}`;
  // Resumo curto demais vira snippet pobre: completa com a descrição do período, até ~155 caracteres
  const description = h ? fitDescription(h.summary.length < 110 ? `${h.summary} ${p.descricao}` : h.summary) : p.descricao;
  const url = urlHoroscopo(params.periodo, params.signo);
  return { title, description, alternates: { canonical: url }, robots: h ? undefined : { index: false },
    openGraph: { images: DEFAULT_OG_IMAGES, title, description, url, type: 'article', locale: 'pt_BR' } };
}

export default async function HoroscopoSignoPage({ params }: Props) {
  const signo = signoPorSlug(params.signo);
  if (!ehPeriodo(params.periodo) || !signo) notFound();
  const periodo = params.periodo;
  const info = PERIODOS[periodo];
  const h = await getHoroscopoSigno(periodo, signo.slug);
  return (
    <div className="bg-noite-estrelada relative min-h-screen leading-[1.7] text-lua">
      <div className="mx-auto max-w-[1280px] min-[900px]:grid min-[900px]:grid-cols-[250px_minmax(0,1fr)] min-[900px]:items-start">
        <BlogSidebar horoscopoAberto />
        <main className="mx-auto min-w-0 max-w-[1040px] px-4 pb-16 pt-5 min-[900px]:pl-6">
          <article className="mx-auto max-w-[720px]">
            <header className="mb-2 mt-3 text-center">
              <p className="mb-1.5 mt-0 text-[13px] font-bold uppercase tracking-[.12em] text-laranja">{info.titulo}</p>
              <h1 className="my-2 text-[clamp(28px,5vw,40px)] font-normal leading-[1.15] text-white [font-family:var(--font-serif,Georgia,serif)]"><span className="text-[1.1em] text-laranja" aria-hidden="true">{signo.glifo}</span> {signo.nome}</h1>
              {h && <p className="text-[13px] text-lilas-suave">Edição: {h.period_label}</p>}
            </header>
            <HoroscopeTabs atual={periodo} signo={signo.slug} />
            <ul className="m-0 mb-3 flex list-none flex-wrap justify-center gap-1.5 p-0" aria-label="Escolher outro signo">
              {SIGNOS.map((s) => (
                <li key={s.slug}><Link href={`/blog/horoscopo/${periodo}/${s.slug}`} aria-current={s.slug === signo.slug ? 'page' : undefined}
                  className={`inline-flex min-h-10 items-center gap-1.5 rounded-xl border px-3 text-sm no-underline hover:border-laranja focus-visible:border-laranja ${s.slug === signo.slug ? 'border-laranja bg-laranja/[.18] text-white' : 'border-white/[.14] text-lilas-claro'}`} title={s.nome}>
                  <span className="text-lg text-laranja" aria-hidden="true">{s.glifo}</span><span className="max-[520px]:hidden">{s.nome}</span></Link></li>
              ))}
            </ul>
            {!h ? (
              <p role="status" className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-center text-[17px] text-lilas-claro">☽ O {info.titulo.toLowerCase()} de {signo.nome} ainda não foi publicado. Volte em breve.</p>
            ) : (
              <>
                <p className="my-[22px] border-l-[3px] border-laranja pl-4 text-[20px] italic leading-[1.6] text-dourado-claro [font-family:var(--font-serif,Georgia,serif)]">{h.summary}</p>
                {h.areas.map((a) => (
                  <section key={a.id}><h2 className="mb-2.5 mt-9 text-2xl font-normal leading-normal text-white [font-family:var(--font-serif,Georgia,serif)] before:mr-2.5 before:align-middle before:text-[.6em] before:text-laranja before:content-['✦']">{a.title}</h2><p className="mb-[1em] text-[18px] text-lilas-claro">{a.text}</p></section>
                ))}
                <p className="my-[22px] rounded-r-[14px] border-l-[3px] border-laranja bg-white/[.06] px-[18px] py-3.5 text-lilas-claro"><strong>Para {info.quando}:</strong> {h.tip}</p>
              </>
            )}
            <p className="my-6 rounded-[14px] border border-white/[.14] bg-white/[.06] px-4 py-3.5 text-sm text-lilas-claro">Astrologia é uma tradição simbólica de autoconhecimento: o texto fala de tendências, não de certezas, e não substitui orientação médica, jurídica ou financeira.</p>
            <Link href="/blog/mapa-astral-gratis" className="mx-auto mt-7 block w-fit min-h-12 rounded-[14px] bg-laranja px-7 font-bold leading-12 text-roxo-noite no-underline hover:brightness-[1.08] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-laranja">Receber meu mini mapa astral grátis por e-mail</Link>
          </article>
        </main>
      </div>
    </div>
  );
}
