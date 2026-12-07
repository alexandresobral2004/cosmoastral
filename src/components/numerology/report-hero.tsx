import React from 'react';
import type { NumerologyReport } from '../../services/api';
import { NumberImage } from './number-image';
import { formatDate } from './report-meta';
import { BTN_GHOST, EYEBROW, FONT_SERIF } from './report-classes';

export const ReportHero = ({ report }: { report: NumerologyReport }) => (
  <header className="relative isolate overflow-hidden rounded-3xl border border-border text-white after:absolute after:inset-0 after:-z-[1] after:content-[''] after:bg-[linear-gradient(180deg,rgba(10,8,24,0.55),rgba(10,8,24,0.9))]">
    <div
      className="absolute inset-0 -z-[2] bg-[url('/numerologia/hero.jpg')] bg-[30%_center] bg-cover bg-no-repeat"
      aria-hidden="true"
    />
    <div className="p-[clamp(1.5rem,5vw,3.5rem)] text-center">
      <p className={EYEBROW}>Relatório detalhado · numerologia pitagórica</p>
      {/* o título global é escuro no tema claro: sobre a capa escura ele sumia */}
      <h2 className={`m-0 text-[inherit] ${FONT_SERIF} text-[clamp(2rem,5vw,3.25rem)] font-bold leading-[1.1] text-balance`}>
        {report.nome}
      </h2>
      <p className="mb-8 mt-3 text-white/82">
        Nascimento em {formatDate(report.data_nascimento)} · {report.idade} anos
      </p>
      <ul
        className="mx-auto my-0 grid max-w-[56rem] list-none grid-cols-4 gap-5 p-0 max-[720px]:grid-cols-2"
        aria-label="Os quatro números principais do seu mapa"
      >
        {report.capa.destaques.map(item => (
          <li key={item.chave} className="flex flex-col items-center gap-2">
            <NumberImage number={item.numero} />
            <span className="text-[0.75rem] font-semibold uppercase tracking-[0.1em] text-accent">{item.rotulo}</span>
            <span className="text-[0.8125rem] leading-[1.4] text-white/85">{item.palavras}</span>
          </li>
        ))}
      </ul>
      <div className="mt-8">
        <button type="button" className={BTN_GHOST} onClick={() => window.print()}>
          Imprimir ou salvar em PDF
        </button>
      </div>
    </div>
  </header>
);
