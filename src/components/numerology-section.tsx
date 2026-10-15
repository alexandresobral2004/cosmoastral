import React from 'react';
import { useLanguage } from '../i18n';
import { OnboardingData } from './onboarding';
import { NumerologyReportView } from './numerology-report';

interface NumerologySectionProps {
  userData: OnboardingData;
  onBack: () => void;
}

/** Numerologia: a página inicial e o relatório detalhado (cálculo e textos com fonte, história e dívidas cármicas). */
export const NumerologySection = ({ onBack }: NumerologySectionProps) => {
  const { language } = useLanguage();
  return (
    <div className="dashboard-section-container">
      <NumerologyReportView language={language === 'en' ? 'en' : 'pt'} onBack={onBack} />
    </div>
  );
};
