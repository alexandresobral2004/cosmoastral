import React, { useState } from 'react';
import { apiService } from '../services/api';
import type { NumerologyReport } from '../services/api';
import { StoryControl, StoryPart, useNumerologyStory } from './numerology/story';
import { Grade } from './numerology/grade';
import { KarmicDebts } from './numerology/karmic-debts';
import { NumerologyLanding } from './numerology/landing';
import { LifeTimeline } from './numerology/life-timeline';
import { ReportHero } from './numerology/report-hero';
import { ReportNav } from './numerology/report-nav';
import { ReportSection } from './numerology/report-section';
import '../styles/numerology-report.css';

const GRADE_EXTRAS = [{ id: 'grade', label: 'Em grade' }];
const NO_EXTRAS: Array<{ id: string; label: string }> = [];

export const ReportContent = ({ report }: { report: NumerologyReport }) => {
  const storyState = useNumerologyStory();
  const sectionIds = new Set(report.secoes.map(section => section.id));
  const partsAfter = (sectionId: string) => (storyState.story?.partes ?? []).filter(p => p.secao === sectionId);
  const orphanParts = (storyState.story?.partes ?? []).filter(p => !sectionIds.has(p.secao));
  return (
  <div className="nr">
    <ReportHero report={report} />
    <ReportNav sections={report.secoes} extras={report.grade ? GRADE_EXTRAS : NO_EXTRAS} />
    <aside className="nr-notice" aria-label="Aviso e método">
      <p className="nr-text">{report.aviso}</p>
      <p className="nr-text">
        Os blocos com a etiqueta <span className="nr-tag">do sistema</span> são montados pelo sistema a partir dos números do seu mapa; os demais
        são sínteses de conteúdo especializado. Ficou com dúvida em algum termo (vibração, C1, R1, DM…)? Veja «Como ler», no fim.
      </p>
      <details className="nr-details">
        <summary>Método</summary>
        <p className="nr-text">{report.metodo}</p>
        {report.nota_metodo && (
          <>
            <h5 className="nr-block-title">Por que a tabela pitagórica</h5>
            <p className="nr-text">{report.nota_metodo.texto}</p>
          </>
        )}
      </details>
    </aside>
    {report.grade && <Grade grade={report.grade} />}
    <LifeTimeline report={report} />
    <StoryControl {...storyState} />
    {report.secoes.map((section, index) => (
      <React.Fragment key={section.id}>
        <ReportSection section={section} index={index} />
        {partsAfter(section.id).map(part => (
          <StoryPart key={part.id} part={part} />
        ))}
      </React.Fragment>
    ))}
    {orphanParts.map(part => (
      <StoryPart key={part.id} part={part} />
    ))}
    <KarmicDebts />
  </div>
  );
};

interface NumerologyReportViewProps {
  language?: 'pt' | 'en';
  onBack?: () => void;
}

/** Página da numerologia: a página inicial e, depois de pedir, o relatório detalhado. */
export const NumerologyReportView = ({ language = 'pt', onBack = () => undefined }: NumerologyReportViewProps) => {
  const [report, setReport] = useState<NumerologyReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);

  const load = async () => {
    setLoading(true);
    setFailed(false);
    try {
      setReport(await apiService.getNumerologyReport());
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  };

  if (!report) {
    return (
      <NumerologyLanding
        language={language}
        loading={loading}
        error={failed ? 'Não foi possível montar o relatório agora. Tente novamente.' : ''}
        onGenerate={load}
        onBack={onBack}
      />
    );
  }

  return (
    <>
      <div className="nr-backbar">
        <button type="button" className="nr-btn nr-btn-outline" onClick={onBack}>
          <span aria-hidden="true">← </span>
          Voltar
        </button>
      </div>
      <ReportContent report={report} />
    </>
  );
};
