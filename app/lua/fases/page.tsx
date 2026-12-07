import { jsonLdHtml } from '@/lib/json-ld';
import type { Metadata } from 'next';
import Link from 'next/link';
import { LUA_FAQ, MOON_SIGNS, PHASE_GUIDE } from '@/content/lua';
import { fmtInstant, getMoonCalendar } from '@/lib/moon-calendar';
import '@/styles/ceu-de-hoje.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

const SITE = 'https://www.cosmoastral.com.br';
const slugOf = (name: string) => MOON_SIGNS.find((s) => s.name === name)?.slug;

export async function generateMetadata(): Promise<Metadata> {
  const cal = await getMoonCalendar();
  const next = cal?.phases[0];
  const title = next ? `Fases da Lua: próxima é ${next.phase} (${next.at.slice(8, 10)}/${next.at.slice(5, 7)})` : 'Fases da Lua: calendário e significados';
  const description = 'Calendário das próximas fases da Lua em horário de Brasília (Nova, Quarto Crescente, Cheia e Quarto Minguante) e o que cada fase significa.';
  return { title, description, alternates: { canonical: `${SITE}/lua/fases` },
    openGraph: { images: DEFAULT_OG_IMAGES, title, description, url: `${SITE}/lua/fases`, type: 'article', locale: 'pt_BR' } };
}

export default async function FasesPage() {
  const cal = await getMoonCalendar();
  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'BreadcrumbList', itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
        { '@type': 'ListItem', position: 2, name: 'Fases da Lua', item: `${SITE}/lua/fases` } ] },
      { '@type': 'FAQPage', mainEntity: LUA_FAQ.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
    ],
  };
  return (
    <main className="ceu">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="ceu-crumb"><Link href="/">CosmoAstral</Link> / <span>Fases da Lua</span></nav>
      <header className="ceu-head">
        <h1>Fases da Lua: calendário e significados</h1>
        <p>As próximas fases principais, em horário de Brasília, calculadas com efemérides astronômicas.</p>
        <Link href="/login" className="ceu-cta">Ver a Lua no meu mapa</Link>
      </header>

      <section aria-labelledby="h-prox">
        <h2 id="h-prox">Próximas fases</h2>
        {!cal ? (
          <p className="ceu-box" role="status">Não foi possível carregar o calendário agora. Tente novamente em alguns minutos.</p>
        ) : (
          <table className="ceu-table">
            <thead><tr><th scope="col">Fase</th><th scope="col">Quando</th><th scope="col">Lua em</th></tr></thead>
            <tbody>
              {cal.phases.slice(0, 12).map((p) => (
                <tr key={p.at}>
                  <th scope="row">{p.phase}</th>
                  <td>{fmtInstant(p.at)}</td>
                  <td><Link href={`/lua/lua-em-${slugOf(p.moon_sign)}`}>{p.moon_sign}</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section aria-labelledby="h-sig">
        <h2 id="h-sig">O que significa cada fase</h2>
        <ul className="ceu-list">
          {PHASE_GUIDE.map((f) => <li key={f.nome}><b>{f.nome}.</b> {f.texto}</li>)}
        </ul>
      </section>

      <section aria-labelledby="h-faq">
        <h2 id="h-faq">Perguntas frequentes</h2>
        {LUA_FAQ.map((f) => <details key={f.q} className="ceu-faq"><summary>{f.q}</summary><p>{f.a}</p></details>)}
      </section>

      <section className="ceu-box">
        <h2>A Lua em cada signo</h2>
        <p>{MOON_SIGNS.map((s, i) => (
          <span key={s.slug}>{i > 0 ? ' · ' : ''}<Link href={`/lua/lua-em-${s.slug}`}>{s.name}</Link></span>
        ))}</p>
        <p><Link href="/ceu-de-hoje">Veja também o céu de hoje</Link></p>
      </section>
      <p className="ceu-note">Conteúdo para reflexão e entretenimento. Não substitui aconselhamento profissional.</p>
    </main>
  );
}
