import React from 'react';
import { BTN_GHOST, BTN_LG_PRIMARY, EYEBROW, FONT_SERIF, NR_ROOT } from './report-classes';

type Language = 'pt' | 'en';

interface LandingProps {
  language: Language;
  loading: boolean;
  error: string;
  onGenerate: () => void;
  onBack: () => void;
}

const TEXT = {
  pt: {
    back: 'Voltar',
    eyebrow: 'Numerologia pitagórica',
    title: 'Os números que regem a sua vida',
    lead: 'Descubra quem você é, o caminho que veio trilhar e o momento que vive agora, a partir do seu nome e da sua data de nascimento.',
    cta: 'Gerar o meu mapa numerológico',
    busy: 'Calculando o seu mapa…',
    note: 'Leva alguns segundos. Cada trecho do relatório traz a obra e a página de origem.',
    features: [
      { image: 'n9', title: 'Seus números-chave', text: 'Caminho do Destino, Motivação, Eu Íntimo e Expressão, calculados pelo seu nome e data de nascimento.' },
      { image: 'n5', title: 'Passado e presente', text: 'Ciclos, desafios, realizações e anos pessoais, com as idades de cada fase da sua vida.' },
      { image: 'n7', title: 'Nome e lições cármicas', text: 'O que as letras do seu nome revelam, o período que cada nome cobre e as dívidas cármicas do seu mapa.' },
    ],
  },
  en: {
    back: 'Back',
    eyebrow: 'Pythagorean numerology',
    title: 'The numbers that rule your life',
    lead: 'Discover who you are, the path you came to walk and the moment you are living now, from your name and birth date.',
    cta: 'Generate my numerology map',
    busy: 'Calculating your map…',
    note: 'It takes a few seconds. Each passage in the report shows its source work and page.',
    features: [
      { image: 'n9', title: 'Your key numbers', text: 'Life Path, Motivation, Inner Self and Expression, calculated from your name and birth date.' },
      { image: 'n5', title: 'Past and present', text: 'Cycles, challenges, achievements and personal years, with the ages of each phase of your life.' },
      { image: 'n7', title: 'Name and karmic lessons', text: 'What the letters of your name reveal, the period each name covers and the karmic debts in your map.' },
    ],
  },
} as const;

/** Página inicial da numerologia, antes de o mapa ser gerado. */
export const NumerologyLanding = ({ language, loading, error, onGenerate, onBack }: LandingProps) => {
  const t = TEXT[language];
  return (
    <div className={`${NR_ROOT} gap-8`}>
      <section
        className="relative isolate flex min-h-[min(70vh,34rem)] flex-col justify-center overflow-hidden rounded-[1.75rem] border border-border p-[clamp(1.25rem,4vw,3rem)] text-white after:absolute after:inset-0 after:-z-[1] after:content-[''] after:bg-[linear-gradient(90deg,rgba(10,8,24,0.94),rgba(10,8,24,0.6)_60%,rgba(10,8,24,0.3))]"
        aria-labelledby="nr-landing-title"
      >
        <div
          className="absolute inset-0 -z-[2] bg-[url('/numerologia/hero.jpg')] bg-[30%_center] bg-cover bg-no-repeat"
          aria-hidden="true"
        />
        <button type="button" className={`${BTN_GHOST} absolute left-4 top-4`} onClick={onBack}>
          <span aria-hidden="true">← </span>
          {t.back}
        </button>
        <div className="max-w-[38rem] pt-10">
          <p className={EYEBROW}>{t.eyebrow}</p>
          <h1
            id="nr-landing-title"
            className={`mb-4 mt-0 ${FONT_SERIF} text-[clamp(2rem,6vw,3.5rem)] font-bold leading-[1.08] text-balance text-white`}
          >
            {t.title}
          </h1>
          <p className="mb-8 mt-0 max-w-[34rem] text-[clamp(1rem,2vw,1.1875rem)] leading-[1.7] text-white/90">{t.lead}</p>
          <button type="button" className={BTN_LG_PRIMARY} onClick={onGenerate} disabled={loading} aria-busy={loading}>
            {loading ? t.busy : t.cta}
          </button>
          <p className="mb-0 mt-4 text-sm text-white/72">{t.note}</p>
          {error && !loading && (
            <p className="mb-0 mt-4 rounded-lg border border-red-300/60 bg-red-600/20 px-3.5 py-2.5 text-white" role="alert">
              {error}
            </p>
          )}
        </div>
      </section>

      <ul className="m-0 grid list-none grid-cols-[repeat(auto-fit,minmax(16rem,1fr))] gap-4 p-0">
        {t.features.map(feature => (
          <li key={feature.title} className="flex flex-col gap-2 overflow-hidden rounded-[1.25rem] border border-border bg-card pb-5">
            <div
              className="h-36 bg-cover bg-center"
              style={{ backgroundImage: `url(/numerologia/${feature.image}.jpg)` }}
              aria-hidden="true"
            />
            <h2 className={`mx-5 mb-0 mt-2 ${FONT_SERIF} text-[1.25rem] font-bold leading-[1.25] text-foreground`}>{feature.title}</h2>
            <p className="mx-5 mb-0 mt-0 max-w-[68ch] text-base leading-[1.75] text-muted-foreground">{feature.text}</p>
          </li>
        ))}
      </ul>
    </div>
  );
};
