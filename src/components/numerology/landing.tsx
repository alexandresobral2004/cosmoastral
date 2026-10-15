import React from 'react';
import '../../styles/numerology-report.css';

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
      { image: 'n5', title: 'Passado, presente e futuro', text: 'Ciclos, desafios, realizações e anos pessoais, com as idades de cada fase da sua vida.' },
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
      { image: 'n5', title: 'Past, present and future', text: 'Cycles, challenges, achievements and personal years, with the ages of each phase of your life.' },
      { image: 'n7', title: 'Name and karmic lessons', text: 'What the letters of your name reveal, the period each name covers and the karmic debts in your map.' },
    ],
  },
} as const;

/** Página inicial da numerologia, antes de o mapa ser gerado. */
export const NumerologyLanding = ({ language, loading, error, onGenerate, onBack }: LandingProps) => {
  const t = TEXT[language];
  return (
    <div className="nr nr-landing">
      <section className="nr-landing-hero" aria-labelledby="nr-landing-title">
        <div className="nr-landing-bg" aria-hidden="true" />
        <button type="button" className="nr-btn nr-btn-ghost nr-landing-back" onClick={onBack}>
          <span aria-hidden="true">← </span>
          {t.back}
        </button>
        <div className="nr-landing-inner">
          <p className="nr-eyebrow">{t.eyebrow}</p>
          <h1 id="nr-landing-title" className="nr-landing-title">{t.title}</h1>
          <p className="nr-landing-lead">{t.lead}</p>
          <button type="button" className="nr-btn nr-btn-primary nr-btn-lg" onClick={onGenerate} disabled={loading} aria-busy={loading}>
            {loading ? t.busy : t.cta}
          </button>
          <p className="nr-landing-note">{t.note}</p>
          {error && !loading && (
            <p className="nr-landing-error" role="alert">{error}</p>
          )}
        </div>
      </section>

      <ul className="nr-landing-features">
        {t.features.map(feature => (
          <li key={feature.title} className="nr-landing-card">
            <div className="nr-landing-card-image" style={{ backgroundImage: `url(/numerologia/${feature.image}.jpg)` }} aria-hidden="true" />
            <h2 className="nr-landing-card-title">{feature.title}</h2>
            <p className="nr-text">{feature.text}</p>
          </li>
        ))}
      </ul>
    </div>
  );
};
