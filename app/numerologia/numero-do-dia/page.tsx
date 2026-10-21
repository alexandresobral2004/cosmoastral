import type { Metadata } from 'next';
import Link from 'next/link';
import { PersonalDayCalculator } from '@/components/personal-day-calculator';
import { NUMERO_FAQ, PERSONAL_NUMBER } from '@/content/numero-do-dia';
import { UNIVERSAL_DAY } from '@/content/ceu-de-hoje';
import { universalDay, parseYMD } from '@/utils/numerology-cycles';
import '@/styles/ceu-de-hoje.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

// A data muda todo dia: renderiza a cada pedido (no fuso de Brasília).
export const dynamic = 'force-dynamic';

const SITE = 'https://www.cosmoastral.com.br';

const todayISO = () => new Date().toLocaleDateString('en-CA', { timeZone: 'America/Sao_Paulo' });
const shortDate = (iso: string) => iso.split('-').reverse().join('/');
const longDate = (iso: string) => {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d).toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
};

export async function generateMetadata(): Promise<Metadata> {
  const iso = todayISO();
  const n = universalDay(parseYMD(iso)!);
  const title = `Número do dia ${shortDate(iso)}: ${n.number} (${PERSONAL_NUMBER[n.number].tema})`;
  const description = `Numerologia de hoje, ${longDate(iso)}: o número do dia é ${n.number}. Veja o significado e calcule o seu dia, mês e ano pessoal.`;
  return {
    title,
    description,
    alternates: { canonical: `${SITE}/numerologia/numero-do-dia` },
    openGraph: { images: DEFAULT_OG_IMAGES, title, description, url: `${SITE}/numerologia/numero-do-dia`, type: 'article', locale: 'pt_BR' },
  };
}

export default function NumeroDoDiaPage() {
  const iso = todayISO();
  const n = universalDay(parseYMD(iso)!);
  const meaning = PERSONAL_NUMBER[n.number];

  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'CosmoAstral', item: `${SITE}/` },
          { '@type': 'ListItem', position: 2, name: 'Numerologia', item: `${SITE}/numerologia/numero-do-dia` },
          { '@type': 'ListItem', position: 3, name: 'Número do dia', item: `${SITE}/numerologia/numero-do-dia` },
        ],
      },
      {
        '@type': 'FAQPage',
        mainEntity: NUMERO_FAQ.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
      },
    ],
  };

  return (
    <main className="ceu">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <nav aria-label="Navegação estrutural" className="ceu-crumb">
        <Link href="/">CosmoAstral</Link> / <span>Numerologia</span> / <span>Número do dia</span>
      </nav>

      <header className="ceu-head">
        <h1>Número do dia: hoje é dia {n.number}</h1>
        <p className="ceu-date">{longDate(iso)}</p>
        <p>{UNIVERSAL_DAY[n.number]}</p>
      </header>

      <section aria-labelledby="h-sig">
        <h2 id="h-sig">O que significa o número {n.number}{n.isMaster ? ` (mestre, reduz a ${n.reduced})` : ''}</h2>
        <p><b>{meaning.tema}.</b> O dia favorece {meaning.favorece} Pede atenção a {meaning.cautela}</p>
        <p>
          Este é o número coletivo do dia, calculado somando o dia, o mês e o ano da data de hoje. Para saber o
          tom do dia para você, calcule o seu dia pessoal abaixo.
        </p>
      </section>

      <PersonalDayCalculator today={iso} />

      <section aria-labelledby="h-faq">
        <h2 id="h-faq">Perguntas frequentes</h2>
        {NUMERO_FAQ.map((f) => (
          <details key={f.q} className="ceu-faq">
            <summary>{f.q}</summary>
            <p>{f.a}</p>
          </details>
        ))}
      </section>

      <section className="ceu-box">
        <h2>Numerologia e astrologia, juntas</h2>
        <p>No CosmoAstral, o seu dia pessoal se cruza com o céu do dia sobre o seu mapa astral.</p>
        <Link href="/login" className="ceu-cta">Ver a minha orientação do dia</Link>
        <p><Link href="/ceu-de-hoje">Veja também o céu de hoje</Link></p>
      </section>

      <p className="ceu-note">
        Conteúdo para reflexão e entretenimento. A numerologia não prevê acontecimentos nem substitui
        aconselhamento médico, jurídico ou financeiro.
      </p>
    </main>
  );
}
