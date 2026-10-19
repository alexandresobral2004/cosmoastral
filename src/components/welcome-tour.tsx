import React, { useEffect, useRef, useState } from 'react';
import { UIIcons } from './ui-icons';
import { useLanguage } from '../i18n';
import { WELCOME, WelcomeIcon } from '../content/welcome';
import '../styles/welcome-tour.css';

const STEPS = ['intro', 'maps', 'daily', 'tips', 'next'] as const;

const MAP_ICONS: Record<WelcomeIcon, React.ComponentType<{ size?: number | string }>> = {
  Compass: UIIcons.Compass,
  Hash: UIIcons.Hash,
  RefreshCw: UIIcons.RefreshCw,
  TrendingUp: UIIcons.TrendingUp,
};

interface WelcomeTourProps {
  /** Quem não tem acesso ao sistema termina o guia indo para Planos. */
  hasAccess: boolean;
  /** Chamado ao terminar, pular ou fechar; `toPlans` é true no botão final de quem precisa assinar. */
  onFinish: (toPlans: boolean) => void;
}

/** Guia de boas-vindas em 5 passos: o que o sistema faz, os mapas, uso no dia a dia, dicas e próximo passo. */
export const WelcomeTour = ({ hasAccess, onFinish }: WelcomeTourProps) => {
  const { language } = useLanguage();
  const text = WELCOME[language === 'en' ? 'en' : 'pt'];
  const [step, setStep] = useState(0);
  const titleRef = useRef<HTMLHeadingElement>(null);
  const last = step === STEPS.length - 1;

  // Cada passo leva o foco ao título (leitor de tela anuncia) e volta ao topo no celular
  useEffect(() => {
    titleRef.current?.focus();
  }, [step]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onFinish(false);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onFinish]);

  const body = () => {
    switch (STEPS[step]) {
      case 'intro':
        return (
          <>
            <h2 ref={titleRef} tabIndex={-1} className="welcome-title">{text.intro.title}</h2>
            <p className="welcome-lead">{text.intro.lead}</p>
            <ul className="welcome-points">
              {text.intro.points.map(point => (
                <li key={point}><UIIcons.Sparkles size={18} /><span>{point}</span></li>
              ))}
            </ul>
            <p className="welcome-note">{text.intro.note}</p>
          </>
        );
      case 'maps':
        return (
          <>
            <h2 ref={titleRef} tabIndex={-1} className="welcome-title">{text.maps.title}</h2>
            <p className="welcome-lead">{text.maps.lead}</p>
            <div className="welcome-cards">
              {text.maps.items.map(item => {
                const Icon = MAP_ICONS[item.icon];
                return (
                  <article key={item.title} className="welcome-card">
                    <span className="welcome-card-icon" aria-hidden="true"><Icon size={22} /></span>
                    <h3>{item.title}</h3>
                    <p>{item.what}</p>
                    <p className="welcome-card-use">{item.use}</p>
                  </article>
                );
              })}
            </div>
          </>
        );
      case 'daily':
        return (
          <>
            <h2 ref={titleRef} tabIndex={-1} className="welcome-title">{text.daily.title}</h2>
            <p className="welcome-lead">{text.daily.lead}</p>
            <div className="welcome-cards">
              {text.daily.situations.map(item => (
                <article key={item.situation} className="welcome-card">
                  <h3>{item.situation}</h3>
                  <p>{item.tip}</p>
                  <p className="welcome-card-use">{item.where}</p>
                </article>
              ))}
            </div>
          </>
        );
      case 'tips':
        return (
          <>
            <h2 ref={titleRef} tabIndex={-1} className="welcome-title">{text.tips.title}</h2>
            <p className="welcome-lead">{text.tips.lead}</p>
            <ol className="welcome-tips">
              {text.tips.items.map(item => <li key={item}>{item}</li>)}
            </ol>
          </>
        );
      default:
        return (
          <>
            <h2 ref={titleRef} tabIndex={-1} className="welcome-title">{text.next.title}</h2>
            <p className="welcome-lead">{text.next.lead}</p>
            <p className="welcome-note">{hasAccess ? text.next.withAccess : text.next.withoutAccess}</p>
          </>
        );
    }
  };

  return (
    <div className="welcome-overlay">
      <div className="welcome-dialog" role="dialog" aria-modal="true" aria-label={text.intro.title}>
        <header className="welcome-header">
          <span className="welcome-step">{text.stepLabel(step + 1, STEPS.length)}</span>
          <button type="button" className="welcome-close" aria-label={text.buttons.close} onClick={() => onFinish(false)}>
            <UIIcons.X size={18} />
          </button>
        </header>
        <div className="welcome-progress" aria-hidden="true">
          {STEPS.map((id, i) => <span key={id} className={i <= step ? 'on' : ''} />)}
        </div>
        <div className="welcome-body">{body()}</div>
        <footer className="welcome-footer">
          {step === 0
            ? <button type="button" className="welcome-btn-ghost" onClick={() => onFinish(false)}>{text.buttons.skip}</button>
            : <button type="button" className="welcome-btn-ghost" onClick={() => setStep(step - 1)}>{text.buttons.back}</button>}
          {last
            ? <button type="button" className="welcome-btn" onClick={() => onFinish(!hasAccess)}>{hasAccess ? text.buttons.start : text.buttons.plans}</button>
            : <button type="button" className="welcome-btn" onClick={() => setStep(step + 1)}>{text.buttons.next}</button>}
        </footer>
      </div>
    </div>
  );
};
