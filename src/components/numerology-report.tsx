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
import { BLOCK_TITLE, BTN_OUTLINE, DETAILS, NR_ROOT, TAG, TEXT } from './numerology/report-classes';

const GRADE_EXTRAS = [{ id: 'grade', label: 'Em grade' }];
const NO_EXTRAS: Array<{ id: string; label: string }> = [];

export const ReportContent = ({ report }: { report: NumerologyReport }) => {
  const storyState = useNumerologyStory();
  const sectionIds = new Set(report.secoes.map(section => section.id));
  const partsAfter = (sectionId: string) => (storyState.story?.partes ?? []).filter(p => p.secao === sectionId);
  const orphanParts = (storyState.story?.partes ?? []).filter(p => !sectionIds.has(p.secao));
  return (
  <div className={`${NR_ROOT} gap-6`}>
    <ReportHero report={report} />
    <ReportNav sections={report.secoes} extras={report.grade ? GRADE_EXTRAS : NO_EXTRAS} />
    <aside className="rounded-r-xl border-l-3 border-solid border-l-accent bg-muted/35 px-5 py-4" aria-label="Aviso e método">
      <p className={TEXT}>{report.aviso}</p>
      <p className={TEXT}>
        Os blocos com a etiqueta <span className={TAG}>do sistema</span> são montados pelo sistema a partir dos números do seu mapa; os demais
        são sínteses de conteúdo especializado. Ficou com dúvida em algum termo (vibração, C1, R1, DM…)? Veja «Como ler», no fim.
      </p>
      <details className={DETAILS}>
        <summary>Método</summary>
        <p className={TEXT}>{report.metodo}</p>
        {report.nota_metodo && (
          <>
            <h5 className={BLOCK_TITLE}>Por que a tabela pitagórica</h5>
            <p className={TEXT}>{report.nota_metodo.texto}</p>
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
      <div className="mb-4">
        <button type="button" className={BTN_OUTLINE} onClick={onBack}>
          <span aria-hidden="true">← </span>
          Voltar
        </button>
      </div>
      <ReportContent report={report} />
    </>
  );
};
