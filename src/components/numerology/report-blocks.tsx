import React from 'react';
import type { NumerologyReportBlock, NumerologyReportItem } from '../../services/api';
import { NumberImage } from './number-image';
import { BLOCK_TITLE, TAG, TEXT } from './report-classes';

const Icon = ({ name }: { name: string }) => {
  const common = { width: 18, height: 18, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, 'aria-hidden': true };
  switch (name) {
    case 'positivo':
      return (<svg {...common}><path d="M12 3l2.2 5.3L20 9l-4.2 3.8L17 18.5 12 15.6 7 18.5l1.2-5.7L4 9l5.8-.7L12 3z" /></svg>);
    case 'negativo':
      return (<svg {...common}><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" /><circle cx="12" cy="12" r="3" /></svg>);
    case 'orientacao':
      return (<svg {...common}><circle cx="12" cy="12" r="9" /><path d="M15.5 8.5l-2 5-5 2 2-5 5-2z" /></svg>);
    case 'pergunta':
      return (<svg {...common}><circle cx="12" cy="12" r="9" /><path d="M9.5 9.5a2.5 2.5 0 114 2c-.8.6-1.5 1-1.5 2M12 17h.01" /></svg>);
    default:
      return (<svg {...common}><path d="M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3V4zM5 17a3 3 0 013-3h11" /></svg>);
  }
};

const SYSTEM_TYPES = new Set(['sistema', 'pergunta']);

const TONE_BASE = 'rounded-[0.875rem] border px-[1.125rem] py-4';
/** Cada tom define a cor da borda uma vez (e o ícone do título, que é o único svg do bloco). */
const TONE: Record<string, string> = {
  positivo: `${TONE_BASE} border-primary/30 bg-primary/8 [&_svg]:text-primary`,
  negativo: `${TONE_BASE} border-accent/35 bg-accent/8 [&_svg]:text-accent`,
  orientacao: `${TONE_BASE} border-border border-l-3 border-l-primary bg-muted/30 [&_svg]:text-primary`,
  pergunta: `${TONE_BASE} border-dashed border-accent/60 text-foreground [&_li]:text-foreground [&_svg]:text-accent`,
};

/** Estilo próprio de cada tipo de bloco, além do tom. */
const TYPE_CLASS: Record<string, string> = {
  sistema: 'rounded-xl bg-muted/35 px-4 py-3',
  conjuncao: '[&_p]:text-foreground',
  repeticao: '[&_p]:text-foreground',
};

export const Block = ({ block }: { block: NumerologyReportBlock }) => {
  const lines = block.texto.split('\n').filter(line => line.trim());

  if (block.tipo === 'palavras') {
    return (
      <div className="m-0 mb-4">
        <h5 className={BLOCK_TITLE}>{block.titulo}</h5>
        <ul className="m-0 mb-2 mt-1 flex list-none flex-wrap gap-2 p-0" data-chips>
          {block.texto.split(',').map(word => (
            <li
              key={word.trim()}
              className="rounded-full border border-accent/45 px-3 py-1 text-[0.8125rem] text-foreground"
            >
              {word.trim()}
            </li>
          ))}
        </ul>
      </div>
    );
  }

  const tone = ['positivo', 'negativo', 'orientacao', 'pergunta'].includes(block.tipo) ? block.tipo : 'texto';
  const toneClass = tone === 'texto' ? '' : TONE[tone];
  return (
    <div className={`m-0 mb-4 ${toneClass} ${TYPE_CLASS[block.tipo] ?? ''}`.trim()}>
      <h5 className={BLOCK_TITLE}>
        {tone !== 'texto' && <Icon name={tone} />}
        {block.titulo}
        {SYSTEM_TYPES.has(block.tipo) && <span className={TAG}>do sistema</span>}
      </h5>
      {block.tipo === 'pergunta' ? (
        <ul className="m-0 mt-1 mb-2 pl-5 leading-[1.7] [&>li]:mb-2">
          {lines.map(line => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      ) : (
        lines.map(line => (
          <p key={line} className={TEXT}>
            {line}
          </p>
        ))
      )}
    </div>
  );
};

export const Item = ({ item }: { item: NumerologyReportItem }) => (
  <article
    className={`border-t border-border py-6 first-of-type:border-t-0 first-of-type:pt-1${
      item.numero !== null ? ' grid grid-cols-[5.5rem_minmax(0,1fr)] gap-6 max-[720px]:grid-cols-[minmax(0,1fr)] max-[720px]:gap-4' : ''
    }`}
  >
    {item.numero !== null && <NumberImage number={item.numero} variant="badge" />}
    <div>
      <h4 className="m-0 mb-4 font-[var(--font-serif)] text-[1.25rem] font-bold leading-[1.3]">{item.rotulo}</h4>
      {item.blocos.map((block, i) => (
        <Block key={`${block.tipo}-${i}`} block={block} />
      ))}
    </div>
  </article>
);
