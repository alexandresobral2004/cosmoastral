import React, { useState } from 'react';
import { apiService } from '../services/api';
import type { NumerologyReport } from '../services/api';
import { StoryControl, StoryPart, useNumerologyStory } from './numerology/story';
import { LifeTimeline } from './numerology/life-timeline';
import { ReportHero } from './numerology/report-hero';
import { ReportNav } from './numerology/report-nav';
import { ReportSection } from './numerology/report-section';
import { shortAuthor } from './numerology/report-meta';
import '../styles/numerology-report.css';

const Teaser = ({ loading, failed, onOpen }: { loading: boolean; failed: boolean; onOpen: () => void }) => (
  <section className="nr-teaser" aria-labelledby="nr-teaser-title">
    <div className="nr-teaser-bg" aria-hidden="true" />
    <div className="nr-teaser-inner">
      <p className="nr-eyebrow">Numerologia pitagórica</p>
      <h2 id="nr-teaser-title" className="nr-teaser-title">Relatório detalhado: passado, presente e futuro</h2>
      <p className="nr-teaser-text">
        Uma leitura completa do seu mapa, com o que está nas entrelinhas de cada número, a leitura pelo seu nome e a orientação para
        o seu momento atual. Cada trecho traz a obra e a página de origem.
      </p>
      <button type="button" className="nr-btn nr-btn-primary" onClick={onOpen} disabled={loading} aria-busy={loading}>
        {loading ? 'Montando relatório…' : 'Ver relatório detalhado'}
      </button>
      {failed && (
        <p className="nr-error" role="alert">
          Não foi possível montar o relatório agora. Tente novamente.
        </p>
      )}
    </div>
  </section>
);

/** Obras citadas no relatório, sem repetição, para a lista de referências. */
const citedWorks = (report: NumerologyReport): Array<{ key: string; autor: string; obra: string }> => {
  const found = new Map<string, { key: string; autor: string; obra: string }>();
  const add = (fonte?: { autor: string; obra: string } | null) => {
    if (fonte && !found.has(`${fonte.autor}|${fonte.obra}`)) {
      found.set(`${fonte.autor}|${fonte.obra}`, { key: shortAuthor(fonte.autor), autor: fonte.autor, obra: fonte.obra });
    }
  };
  report.secoes.forEach(section => {
    add(section.introducao?.fonte);
    section.itens.forEach(item => item.blocos.forEach(block => add(block.fonte)));
  });
  add(report.nota_metodo?.fonte);
  return Array.from(found.values());
};

export const ReportContent = ({ report }: { report: NumerologyReport }) => {
  const storyState = useNumerologyStory();
  const sectionIds = new Set(report.secoes.map(section => section.id));
  const partsAfter = (sectionId: string) => (storyState.story?.partes ?? []).filter(p => p.secao === sectionId);
  const orphanParts = (storyState.story?.partes ?? []).filter(p => !sectionIds.has(p.secao));
  return (
  <div className="nr">
    <ReportHero report={report} />
    <ReportNav sections={report.secoes} />
    <aside className="nr-notice" aria-label="Aviso e método">
      <p className="nr-text">{report.aviso}</p>
      <p className="nr-text">
        Os blocos com a etiqueta <span className="nr-tag">do sistema</span> são montados pelo sistema a partir dos números do seu mapa e
        das palavras da obra; os demais são sínteses da obra, com a página citada.
      </p>
      <details className="nr-details">
        <summary>Método e fontes</summary>
        <p className="nr-text">{report.metodo}</p>
        {report.nota_metodo && (
          <>
            <h5 className="nr-block-title">Por que a tabela pitagórica</h5>
            <p className="nr-text">{report.nota_metodo.texto}</p>
            <p className="nr-cite">{shortAuthor(report.nota_metodo.fonte.autor)}, {report.nota_metodo.fonte.paginas}</p>
          </>
        )}
      </details>
    </aside>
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
    <section className="nr-refs" aria-labelledby="nr-refs-title">
      <h3 id="nr-refs-title" className="nr-block-title">Obras citadas</h3>
      <ul>
        {citedWorks(report).map(work => (
          <li key={`${work.autor}|${work.obra}`}>
            <strong>{work.key}</strong>: {work.autor}, <em>{work.obra}</em>.
          </li>
        ))}
      </ul>
      <p className="nr-cite">{report.fonte.natureza}</p>
    </section>
  </div>
  );
};

export const NumerologyReportView = () => {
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
    return <Teaser loading={loading} failed={failed} onOpen={load} />;
  }

  return <ReportContent report={report} />;
};
