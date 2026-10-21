import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { BlogSidebar } from '@/components/blog-sidebar';
import { HoroscopeTabs } from '@/components/horoscope-tabs';
import { ehPeriodo, getHoroscopoSigno, PERIODOS, signoPorSlug, SIGNOS, urlHoroscopo } from '@/lib/horoscope';
import '@/styles/blog.css';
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
    <div className="blog-page">
      <div className="blog-shell">
        <BlogSidebar horoscopoAberto />
        <main className="blog">
          <article className="blog-article hs-article">
            <header>
              <p className="blog-eyebrow">{info.titulo}</p>
              <h1><span className="hs-glyph" aria-hidden="true">{signo.glifo}</span> {signo.nome}</h1>
              {h && <p className="blog-meta">Edição: {h.period_label}</p>}
            </header>
            <HoroscopeTabs atual={periodo} signo={signo.slug} />
            <ul className="hs-signs" aria-label="Escolher outro signo">
              {SIGNOS.map((s) => (
                <li key={s.slug}><Link href={`/blog/horoscopo/${periodo}/${s.slug}`} aria-current={s.slug === signo.slug ? 'page' : undefined}
                  className={s.slug === signo.slug ? 'hs-sign hs-sign-on' : 'hs-sign'} title={s.nome}>
                  <span aria-hidden="true">{s.glifo}</span><span className="hs-sign-name">{s.nome}</span></Link></li>
              ))}
            </ul>
            {!h ? (
              <p className="blog-note blog-empty" role="status">☽ O {info.titulo.toLowerCase()} de {signo.nome} ainda não foi publicado. Volte em breve.</p>
            ) : (
              <>
                <p className="blog-summary">{h.summary}</p>
                {h.areas.map((a) => (
                  <section key={a.id}><h2>{a.title}</h2><p>{a.text}</p></section>
                ))}
                <p className="hs-tip"><strong>Para {info.quando}:</strong> {h.tip}</p>
              </>
            )}
            <p className="blog-note">Astrologia é uma tradição simbólica de autoconhecimento: o texto fala de tendências, não de certezas, e não substitui orientação médica, jurídica ou financeira.</p>
            <Link href="/blog/mapa-astral-gratis" className="blog-cta">Receber meu mini mapa astral grátis por e-mail</Link>
          </article>
        </main>
      </div>
    </div>
  );
}
