import { jsonLdHtml } from '@/lib/json-ld';
import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { LUA_FAQ, MOON_SIGNS, signBySlug } from '@/content/lua';
import { fmtInstant, getMoonCalendar } from '@/lib/moon-calendar';
import '@/styles/ceu-de-hoje.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const dynamic = 'force-dynamic';

const SITE = 'https://www.cosmoastral.com.br';

type Props = { params: { slug: string } };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const sign = signBySlug(params.slug);
  if (!sign) return { title: 'Página não encontrada', robots: { index: false } };
  const title = `Lua em ${sign.name}: significado e próximas datas`;
  const description = `O que a Lua em ${sign.name} significa no dia a dia (emoções, trabalho e relações) e as próximas datas em que ela passa por ${sign.name}, em horário de Brasília.`;
  const url = `${SITE}/lua/${params.slug}`;
  return { title, description, alternates: { canonical: url }, openGraph: { images: DEFAULT_OG_IMAGES, title, description, url, type: 'article', locale: 'pt_BR' } };
}

export default async function LuaEmSignoPage({ params }: Props) {
  const sign = signBySlug(params.slug);
  if (!sign) notFound();
  const cal = await getMoonCalendar();
  const mine = cal?.passages.filter((p) => p.sign === sign.name) ?? [];
  const now = cal?.current_sign === sign.name && cal.passages[0]?.sign === sign.name ? cal.passages[0] : null;
  const upcoming = mine.filter((p) => p.enter);
  const url = `${SITE}/lua/${params.slug}`;

  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'BreadcrumbList', itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
        { '@type': 'ListItem', position: 2, name: 'Fases da Lua', item: `${SITE}/lua/fases` },
        { '@type': 'ListItem', position: 3, name: `Lua em ${sign.name}`, item: url } ] },
      { '@type': 'FAQPage', mainEntity: LUA_FAQ.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
    ],
  };

  return (
    <main className="ceu">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="ceu-crumb">
        <Link href="/">CosmoAstral</Link> / <Link href="/lua/fases">Fases da Lua</Link> / <span>Lua em {sign.name}</span>
      </nav>
      <header className="ceu-head">
        <h1>Lua em {sign.name}: significado e próximas datas</h1>
        <p>{sign.lead}</p>
        <p className="ceu-date">Signo de {sign.element} · regente: {sign.ruler}</p>
        <Link href="/login" className="ceu-cta">Ver a minha orientação do dia</Link>
      </header>

      {now && (
        <p className="ceu-alerts" role="status"><span style={{ background: '#fff4d6', color: '#5b4300', borderRadius: 12, padding: '10px 12px', display: 'block' }}>
          🌙 A Lua está em {sign.name} agora{now.leave ? `, até ${fmtInstant(now.leave)}` : ''}.
        </span></p>
      )}

      <section aria-labelledby="h-emo">
        <h2 id="h-emo">Como são as emoções com a Lua em {sign.name}</h2>
        <p>{sign.feelings}</p>
      </section>

      <section aria-labelledby="h-dia">
        <h2 id="h-dia">No dia a dia</h2>
        <ul className="ceu-list">{sign.daily.map((d) => <li key={d}>{d}</li>)}</ul>
        <p><b>Atenção:</b> {sign.care}</p>
      </section>

      <section aria-labelledby="h-datas">
        <h2 id="h-datas">Próximas passagens da Lua por {sign.name}</h2>
        {!cal ? (
          <p className="ceu-box" role="status">Não foi possível carregar as datas agora. Tente novamente em alguns minutos.</p>
        ) : upcoming.length === 0 && !now ? (
          <p>Não há passagem da Lua por {sign.name} nos próximos 90 dias.</p>
        ) : (
          <table className="ceu-table">
            <thead><tr><th scope="col">Entra</th><th scope="col">Sai</th></tr></thead>
            <tbody>
              {upcoming.map((p) => (
                <tr key={p.enter}><td>{p.enter ? fmtInstant(p.enter) : ''}</td><td>{p.leave ? fmtInstant(p.leave) : '—'}</td></tr>
              ))}
            </tbody>
          </table>
        )}
        <p className="ceu-note">Horário de Brasília. A Lua muda de signo a cada dois dias e meio, aproximadamente.</p>
      </section>

      <section aria-labelledby="h-faq">
        <h2 id="h-faq">Perguntas frequentes</h2>
        {LUA_FAQ.map((f) => <details key={f.q} className="ceu-faq"><summary>{f.q}</summary><p>{f.a}</p></details>)}
      </section>

      <section className="ceu-box">
        <h2>A Lua em outros signos</h2>
        <p>{MOON_SIGNS.filter((s) => s.slug !== sign.slug).map((s, i) => (
          <span key={s.slug}>{i > 0 ? ' · ' : ''}<Link href={`/lua/lua-em-${s.slug}`}>{s.name}</Link></span>
        ))}</p>
        <p><Link href="/lua/fases">Calendário das fases da Lua</Link> · <Link href="/ceu-de-hoje">Céu de hoje</Link></p>
      </section>
      <p className="ceu-note">Conteúdo para reflexão e entretenimento. Não substitui aconselhamento profissional.</p>
    </main>
  );
}
