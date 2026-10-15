import React from 'react';
import type { NumerologyReport, NumerologyReportCycle } from '../../services/api';
import { CYCLE_NAMES } from './report-meta';

const isCurrent = (segment: NumerologyReportCycle, age: number) =>
  segment.inicio <= age && (segment.fim === null || age <= segment.fim);

const Row = ({ title, segments, total, age, named }: {
  title: string;
  segments: NumerologyReportCycle[];
  total: number;
  age: number;
  named?: boolean;
}) => (
  <div className="nr-tl-row">
    <span className="nr-tl-row-title">{title}</span>
    <ol className="nr-tl-track">
      {segments.map(segment => {
        const end = segment.fim ?? total - 1;
        const width = ((end - segment.inicio + 1) / total) * 100;
        return (
          <li
            key={segment.id}
            className={`nr-tl-seg${isCurrent(segment, age) ? ' nr-tl-seg-current' : ''}`}
            style={{ flexBasis: `${width}%` }}
          >
            <span className="nr-tl-seg-number">{segment.numero}</span>
            <span className="nr-tl-seg-label">
              {segment.id}
              {named && CYCLE_NAMES[segment.id] ? ` · ${CYCLE_NAMES[segment.id]}` : ''}
            </span>
            <span className="nr-tl-seg-ages">
              {segment.inicio}–{segment.fim ?? '…'}
            </span>
          </li>
        );
      })}
    </ol>
  </div>
);

export const LifeTimeline = ({ report }: { report: NumerologyReport }) => {
  const { ciclos, realizacoes } = report.mapa;
  const total = Math.max(90, report.idade + 15);
  const birthYear = Number(report.data_nascimento.slice(0, 4));
  const marker = Math.min(100, (report.idade / total) * 100);
  const ticks = [0, 28, 56, total].map(age => ({ age, year: birthYear + age }));
  return (
    <figure className="nr-timeline">
      <figcaption className="nr-timeline-title">A linha do tempo da sua vida</figcaption>
      <p className="nr-purpose"><strong>O que esta parte mostra:</strong> as fases da sua vida em uma faixa só: os três ciclos e as quatro realizações, e onde você está hoje. Os detalhes de cada fase estão em «Passado» e «Presente».</p>
      <div
        className="nr-tl"
        role="img"
        aria-label={`Ciclos e realizações da sua vida. Você está aos ${report.idade} anos, no ciclo ${
          ciclos.find(c => isCurrent(c, report.idade))?.id ?? ''
        }.`}
      >
        <div className="nr-tl-marker" style={{ left: `${marker}%` }}>
          <span>Você, {report.idade} anos</span>
        </div>
        <Row title="Ciclos" segments={ciclos} total={total} age={report.idade} named />
        <Row title="Realizações" segments={realizacoes} total={total} age={report.idade} />
        <div className="nr-tl-ticks" aria-hidden="true">
          {ticks.map(tick => (
            <span key={tick.age} style={{ left: `${(tick.age / total) * 100}%` }}>
              {tick.age} anos<br />
              {tick.year}
            </span>
          ))}
        </div>
      </div>
    </figure>
  );
};
