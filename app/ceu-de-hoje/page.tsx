import type { Metadata } from 'next';
import Link from 'next/link';
import {
  ASPECT_MEANING, FAQ, MOON_PHASE, MOON_SIGN, PLANET_ROLE, UNIVERSAL_DAY,
} from '@/content/ceu-de-hoje';
import '@/styles/ceu-de-hoje.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

// Renderizada no servidor a cada pedido; o dado do céu fica em cache por 30 minutos.
export const dynamic = 'force-dynamic';

const SITE = 'https://www.cosmoastral.com.br';
const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface Sky {
  date: string;
  positions: Array<{ planet: string; sign: string; degree: number; retrograde: boolean }>;
  moon: { sign: string | null; phase: string | null };
  void_of_course: { active: boolean; ends_at_utc: string | null };
  aspects: Array<{ a: string; b: string; aspect: string; orb: number }>;
  universal_day: number;
  mercury_retrograde: boolean;
}

async function getSky(): Promise<Sky | null> {
  try {
    const res = await fetch(`${API}/api/public/sky-today`, { next: { revalidate: 1800 } });
    return res.ok ? ((await res.json()) as Sky) : null;
  } catch {
    return null;
  }
}

const longDate = (iso: string) => {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d).toLocaleDateString('pt-BR', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
  });
};

const shortDate = (iso: string) => iso.split('-').reverse().join('/');

const headline = (sky: Sky | null) => {
  const sun = sky?.positions.find((p) => p.planet === 'Sol');
  if (!sky || !sun || !sky.moon.sign) return 'Céu de hoje';
  return `Céu de hoje: ${sky.moon.phase ?? 'Lua'} em ${sky.moon.sign} e Sol em ${sun.sign}`;
};

export async function generateMetadata(): Promise<Metadata> {
  const sky = await getSky();
  const title = sky
    ? `Céu de hoje ${shortDate(sky.date)}: ${sky.moon.phase ?? 'Lua'} em ${sky.moon.sign ?? ''}`.trim()
    : 'Céu de hoje: Lua, planetas e aspectos';
  const description = sky
    ? `Planetas, fase da Lua, Lua fora de curso, aspectos e número do dia ${longDate(sky.date)}, calculados com efemérides astronômicas.`
    : 'Posições dos planetas, fase da Lua, Lua fora de curso, aspectos e número do dia, atualizados todos os dias.';
  return {
    title,
    description,
    alternates: { canonical: `${SITE}/ceu-de-hoje` },
    openGraph: { images: DEFAULT_OG_IMAGES, title, description, url: `${SITE}/ceu-de-hoje`, type: 'article', locale: 'pt_BR' },
  };
}

export default async function CeuDeHojePage() {
  const sky = await getSky();

  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
          { '@type': 'ListItem', position: 2, name: 'Céu de hoje', item: `${SITE}/ceu-de-hoje` },
        ],
      },
      {
        '@type': 'FAQPage',
        mainEntity: FAQ.map((f) => ({
          '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a },
        })),
      },
    ],
  };

  return (
    <main className="ceu">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="ceu-crumb">
        <Link href="/">CosmoAstral</Link> / <span>Céu de hoje</span>
      </nav>

      <header className="ceu-head">
        <h1>{headline(sky)}</h1>
        {sky && <p className="ceu-date">{longDate(sky.date)}</p>}
        <p>
          As posições abaixo são calculadas com efemérides astronômicas e valem para todo mundo. O que muda
          para você é o seu mapa astral.
        </p>
        <Link href="/login" className="ceu-cta">Ver o meu dia grátis</Link>
      </header>

      {!sky ? (
        <p className="ceu-box" role="status">
          Não foi possível carregar o céu de hoje agora. Tente novamente em alguns minutos.
        </p>
      ) : (
        <>
          {(sky.void_of_course.active || sky.mercury_retrograde) && (
            <ul className="ceu-alerts">
              {sky.void_of_course.active && (
                <li>
                  ⏳ A Lua está fora de curso{sky.void_of_course.ends_at_utc ? ` até ${sky.void_of_course.ends_at_utc} (UTC)` : ''}:
                  prefira rotina e descanso a começar algo importante.
                </li>
              )}
              {sky.mercury_retrograde && (
                <li>☿ Mercúrio está retrógrado: revise mensagens, contratos e planos antes de fechar.</li>
              )}
            </ul>
          )}

          <section aria-labelledby="h-resumo">
            <h2 id="h-resumo">Resumo do dia</h2>
            <ul className="ceu-list">
              {sky.moon.phase && sky.moon.sign && (
                <li>
                  <b>{sky.moon.phase} em {sky.moon.sign}.</b>{' '}
                  {MOON_PHASE[sky.moon.phase] ? `Fase: ${MOON_PHASE[sky.moon.phase]} ` : ''}
                  {MOON_SIGN[sky.moon.sign] ? `Signo: ${MOON_SIGN[sky.moon.sign]}` : ''}
                </li>
              )}
              <li>
                <b>Número do dia: {sky.universal_day}.</b> {UNIVERSAL_DAY[sky.universal_day]}
              </li>
            </ul>
          </section>

          <section aria-labelledby="h-pos">
            <h2 id="h-pos">Posição dos planetas hoje</h2>
            <table className="ceu-table">
              <thead>
                <tr><th scope="col">Astro</th><th scope="col">Signo</th><th scope="col">Grau</th><th scope="col">Rege</th></tr>
              </thead>
              <tbody>
                {sky.positions.map((p) => (
                  <tr key={p.planet}>
                    <th scope="row">{p.planet}{p.retrograde ? ' (retrógrado)' : ''}</th>
                    <td>{p.sign}</td>
                    <td>{p.degree}°</td>
                    <td>{PLANET_ROLE[p.planet]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>

          <section aria-labelledby="h-asp">
            <h2 id="h-asp">Aspectos do dia</h2>
            {sky.aspects.length === 0 ? (
              <p>Hoje não há aspectos próximos do exato entre os planetas.</p>
            ) : (
              <ul className="ceu-list">
                {sky.aspects.map((a) => (
                  <li key={`${a.a}-${a.b}-${a.aspect}`}>
                    <b>{a.a} em {ASPECT_MEANING[a.aspect].nome.toLowerCase()} com {a.b}</b>
                    {a.orb < 0.5 ? ' (quase exato)' : ` (${a.orb.toFixed(1).replace('.', ',')}° de distância)`}:{' '}
                    {ASPECT_MEANING[a.aspect].texto}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}

      <section aria-labelledby="h-faq">
        <h2 id="h-faq">Perguntas frequentes</h2>
        {FAQ.map((f) => (
          <details key={f.q} className="ceu-faq">
            <summary>{f.q}</summary>
            <p>{f.a}</p>
          </details>
        ))}
      </section>

      <section className="ceu-box">
        <h2>O céu de hoje, no seu mapa</h2>
        <p>Veja o clima do dia, o seu dia pessoal na numerologia e o que fazer e evitar.</p>
        <Link href="/login" className="ceu-cta">Criar meu mapa grátis</Link>
      </section>

      <p className="ceu-note">
        Conteúdo para reflexão e entretenimento. Astrologia e numerologia não substituem aconselhamento
        médico, jurídico ou financeiro.
      </p>
    </main>
  );
}
