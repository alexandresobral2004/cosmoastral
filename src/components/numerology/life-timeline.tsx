import React from 'react';
import type { NumerologyReport, NumerologyReportCycle } from '../../services/api';
import { CYCLE_NAMES } from './report-meta';
import { FONT_SERIF, PURPOSE } from './report-classes';

const SEG_BASE = 'flex min-w-0 flex-col justify-center rounded-[0.625rem] border px-2.5 py-2 max-[720px]:p-1.5';
const SEG_NORMAL = 'border-primary/35 bg-primary/10';
const SEG_CURRENT = 'border-accent bg-accent/20 shadow-[0_0_0_2px_hsl(var(--accent)/0.25)]';
const SEG_TEXT = 'overflow-hidden text-ellipsis whitespace-nowrap text-[0.75rem] leading-[1.3] text-muted-foreground';

const isCurrent = (segment: NumerologyReportCycle, age: number) =>
  segment.inicio <= age && (segment.fim === null || age <= segment.fim);

const Row = ({ title, segments, total, age, named }: {
  title: string;
  segments: NumerologyReportCycle[];
  total: number;
  age: number;
  named?: boolean;
}) => (
  <div className="flex flex-col gap-1.5">
    <span className="text-[0.75rem] font-semibold uppercase tracking-[0.08em] text-muted-foreground">{title}</span>
    <ol className="m-0 flex list-none gap-[3px] p-0">
      {segments.map(segment => {
        const end = segment.fim ?? total - 1;
        const width = ((end - segment.inicio + 1) / total) * 100;
        return (
          <li
            key={segment.id}
            className={`${SEG_BASE} ${isCurrent(segment, age) ? SEG_CURRENT : SEG_NORMAL}`}
            data-current={isCurrent(segment, age) || undefined}
            style={{ flexBasis: `${width}%` }}
          >
            <span className={`${FONT_SERIF} text-[1.375rem] font-bold leading-none`}>{segment.numero}</span>
            <span className={SEG_TEXT}>
              {segment.id}
              {named && CYCLE_NAMES[segment.id] ? ` · ${CYCLE_NAMES[segment.id]}` : ''}
            </span>
            <span className={SEG_TEXT}>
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
    <figure className="m-0 rounded-[1.25rem] border border-border bg-card p-6">
      <figcaption className={`mb-9 mt-0 ${FONT_SERIF} text-[1.25rem] font-bold`}>A linha do tempo da sua vida</figcaption>
      <p className={PURPOSE}><strong>O que esta parte mostra:</strong> as fases da sua vida em uma faixa só: os três ciclos e as quatro realizações, e onde você está hoje. Os detalhes de cada fase estão em «Passado» e «Presente».</p>
      <div
        className="relative flex flex-col gap-4 pb-11 pt-7"
        role="img"
        aria-label={`Ciclos e realizações da sua vida. Você está aos ${report.idade} anos, no ciclo ${
          ciclos.find(c => isCurrent(c, report.idade))?.id ?? ''
        }.`}
      >
        <div
          className="pointer-events-none absolute top-1 z-[2] h-6 w-[2px] bg-accent after:absolute after:-bottom-[5px] after:left-1/2 after:h-2.5 after:w-2.5 after:-translate-x-1/2 after:rotate-45 after:rounded-[2px] after:bg-accent after:content-['']"
          style={{ left: `${marker}%` }}
        >
          <span className="pointer-events-none absolute left-1/2 top-0 -translate-x-1/2 -translate-y-full whitespace-nowrap rounded-full bg-accent px-2.5 py-0.5 text-[0.75rem] font-semibold text-white">
            Você, {report.idade} anos
          </span>
        </div>
        <Row title="Ciclos" segments={ciclos} total={total} age={report.idade} named />
        <Row title="Realizações" segments={realizacoes} total={total} age={report.idade} />
        <div className="absolute bottom-0 left-0 right-0 h-9" aria-hidden="true">
          {ticks.map(tick => (
            <span
              key={tick.age}
              className="absolute -translate-x-1/2 whitespace-nowrap text-center text-[0.75rem] leading-[1.3] text-muted-foreground first:translate-x-0 first:text-left last:-translate-x-full last:text-right"
              style={{ left: `${(tick.age / total) * 100}%` }}
            >
              {tick.age} anos<br />
              {tick.year}
            </span>
          ))}
        </div>
      </div>
    </figure>
  );
};
