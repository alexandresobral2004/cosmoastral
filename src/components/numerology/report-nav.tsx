import React, { useEffect, useState } from 'react';
import type { NumerologyReportSection } from '../../services/api';
import { SECTION_META, sectionAnchor } from './report-meta';

export const ReportNav = ({ sections }: { sections: NumerologyReportSection[] }) => {
  const [active, setActive] = useState<string>(sections[0]?.id ?? '');

  useEffect(() => {
    if (typeof IntersectionObserver === 'undefined') return;
    const observer = new IntersectionObserver(
      entries => {
        const visible = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible[0]) setActive(visible[0].target.id.replace('nr-', ''));
      },
      { rootMargin: '-20% 0px -65% 0px' }
    );
    sections.forEach(section => {
      const el = document.getElementById(sectionAnchor(section.id));
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, [sections]);

  return (
    <nav className="nr-nav" aria-label="Seções do relatório">
      <ol>
        {sections.map(section => (
          <li key={section.id}>
            <a
              href={`#${sectionAnchor(section.id)}`}
              className={`nr-nav-link${active === section.id ? ' nr-nav-link-active' : ''}`}
              aria-current={active === section.id ? 'true' : undefined}
            >
              {SECTION_META[section.id]?.label ?? section.titulo}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
};
