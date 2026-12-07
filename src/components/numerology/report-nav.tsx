import React, { useEffect, useState } from 'react';
import type { NumerologyReportSection } from '../../services/api';
import { SECTION_META, sectionAnchor } from './report-meta';
import { NAV_LINK_ACTIVE } from './report-classes';

const NO_EXTRAS: Array<{ id: string; label: string }> = [];

const LINK =
  'inline-flex min-h-10 items-center whitespace-nowrap rounded-full px-3.5 text-sm font-medium text-muted-foreground no-underline transition-[background,color] duration-150 ease-in-out hover:bg-muted/60 hover:text-foreground focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent max-[720px]:min-h-11';

const linkClass = (isActive: boolean) => (isActive ? `${LINK} ${NAV_LINK_ACTIVE}` : LINK);

export const ReportNav = ({ sections, extras = NO_EXTRAS }: { sections: NumerologyReportSection[]; extras?: Array<{ id: string; label: string }> }) => {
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
    [...extras, ...sections].forEach(section => {
      const el = document.getElementById(sectionAnchor(section.id));
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, [sections, extras]);

  return (
    <nav
      className="sticky top-0 z-20 rounded-full border border-border bg-background/88 backdrop-blur-[10px]"
      aria-label="Seções do relatório"
    >
      <ol className="m-0 flex list-none gap-1 overflow-x-auto p-1.5 [scrollbar-width:thin]">
        {extras.map(extra => (
          <li key={extra.id}>
            <a href={`#${sectionAnchor(extra.id)}`} className={linkClass(active === extra.id)}>
              {extra.label}
            </a>
          </li>
        ))}
        {sections.map(section => (
          <li key={section.id}>
            <a
              href={`#${sectionAnchor(section.id)}`}
              className={linkClass(active === section.id)}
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
