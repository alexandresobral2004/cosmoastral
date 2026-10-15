import React from 'react';
import type { NumerologyReport } from '../../services/api';
import { NumberImage } from './number-image';
import { formatDate } from './report-meta';

export const ReportHero = ({ report }: { report: NumerologyReport }) => (
  <header className="nr-hero">
    <div className="nr-hero-bg" aria-hidden="true" />
    <div className="nr-hero-inner">
      <p className="nr-eyebrow">Relatório detalhado · numerologia pitagórica</p>
      <h2 className="nr-hero-title">{report.nome}</h2>
      <p className="nr-hero-meta">
        Nascimento em {formatDate(report.data_nascimento)} · {report.idade} anos
      </p>
      <ul className="nr-medallions" aria-label="Os quatro números principais do seu mapa">
        {report.capa.destaques.map(item => (
          <li key={item.chave} className="nr-medallion">
            <NumberImage number={item.numero} className="nr-medallion-img" />
            <span className="nr-medallion-label">{item.rotulo}</span>
            <span className="nr-medallion-words">{item.palavras}</span>
          </li>
        ))}
      </ul>
      <div className="nr-hero-actions">
        <button type="button" className="nr-btn nr-btn-ghost" onClick={() => window.print()}>
          Imprimir ou salvar em PDF
        </button>
      </div>
    </div>
  </header>
);
