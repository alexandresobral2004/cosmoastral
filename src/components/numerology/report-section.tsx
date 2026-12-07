import React from 'react';
import type { NumerologyReportSection } from '../../services/api';
import { Item } from './report-blocks';
import { SECTION_META, sectionAnchor } from './report-meta';
import { FONT_SERIF, LEAD, PURPOSE, SECTION, SECTION_HEADER, SECTION_TITLE, TEXT } from './report-classes';

export const ReportSection = ({ section, index }: { section: NumerologyReportSection; index: number }) => {
  const meta = SECTION_META[section.id];
  const titleId = `${sectionAnchor(section.id)}-title`;
  return (
    <section id={sectionAnchor(section.id)} className={SECTION} aria-labelledby={titleId}>
      {meta?.banner && (
        <div
          className="mb-6 h-[9.5rem] rounded-2xl bg-cover bg-no-repeat shadow-[inset_0_0_0_1px_hsl(var(--accent)/0.3)]"
          style={{ backgroundImage: `url(/numerologia/${meta.banner}.jpg)`, backgroundPosition: meta.position }}
          aria-hidden="true"
        />
      )}
      <header className={SECTION_HEADER}>
        <span className={`${FONT_SERIF} text-[2.5rem] font-bold leading-none text-accent/60`} aria-hidden="true">
          {String(index + 1).padStart(2, '0')}
        </span>
        <h3 id={titleId} className={SECTION_TITLE}>
          {section.titulo}
        </h3>
      </header>
      {section.proposito && (
        <p className={PURPOSE}>
          <strong>O que esta parte mostra:</strong> {section.proposito}
        </p>
      )}
      {section.introducao && (
        <div className={LEAD}>
          <p className={TEXT}>{section.introducao.texto}</p>
        </div>
      )}
      {section.itens.length === 0 && <p className={TEXT}>Nenhum período nesta fase.</p>}
      {section.itens.map(item => (
        <Item key={item.rotulo} item={item} />
      ))}
    </section>
  );
};
