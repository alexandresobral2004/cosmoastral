import React from 'react';
import type { NumerologyReportSection } from '../../services/api';
import { Item } from './report-blocks';
import { SECTION_META, sectionAnchor, shortCite } from './report-meta';

export const ReportSection = ({ section, index }: { section: NumerologyReportSection; index: number }) => {
  const meta = SECTION_META[section.id];
  const titleId = `${sectionAnchor(section.id)}-title`;
  return (
    <section id={sectionAnchor(section.id)} className={`nr-section nr-section-${section.id}`} aria-labelledby={titleId}>
      {meta?.banner && (
        <div
          className="nr-banner"
          style={{ backgroundImage: `url(/numerologia/${meta.banner}.jpg)`, backgroundPosition: meta.position }}
          aria-hidden="true"
        />
      )}
      <header className="nr-section-header">
        <span className="nr-section-index" aria-hidden="true">
          {String(index + 1).padStart(2, '0')}
        </span>
        <h3 id={titleId} className="nr-section-title">
          {section.titulo}
        </h3>
      </header>
      {section.proposito && (
        <p className="nr-purpose">
          <strong>O que esta parte mostra:</strong> {section.proposito}
        </p>
      )}
      {section.introducao && (
        <div className="nr-lead">
          <p className="nr-text">{section.introducao.texto}</p>
          {section.introducao.fonte && (
            <p className="nr-cite">{shortCite(section.introducao.fonte)}</p>
          )}
        </div>
      )}
      {section.itens.length === 0 && <p className="nr-text">Nenhum período nesta fase.</p>}
      {section.itens.map(item => (
        <Item key={item.rotulo} item={item} />
      ))}
    </section>
  );
};
