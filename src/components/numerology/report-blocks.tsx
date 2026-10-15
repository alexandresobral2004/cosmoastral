import React from 'react';
import type { NumerologyReportBlock, NumerologyReportItem } from '../../services/api';
import { NumberImage } from './number-image';
import { shortCite } from './report-meta';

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

const Source = ({ fonte }: { fonte: NonNullable<NumerologyReportBlock['fonte']> }) => (
  <p className="nr-cite">
    <Icon name="livro" />
    <span>{shortCite(fonte)}</span>
  </p>
);

const SYSTEM_TYPES = new Set(['sistema', 'pergunta']);

export const Block = ({ block, showCite = true }: { block: NumerologyReportBlock; showCite?: boolean }) => {
  const lines = block.texto.split('\n').filter(line => line.trim());

  if (block.titulo === 'Já apresentado') {
    return <p className="nr-xref">{block.texto}</p>;
  }

  if (block.tipo === 'palavras') {
    return (
      <div className="nr-block nr-block-palavras">
        <h5 className="nr-block-title">{block.titulo}</h5>
        <ul className="nr-chips">
          {block.texto.split(',').map(word => (
            <li key={word.trim()}>{word.trim()}</li>
          ))}
        </ul>
        {block.fonte && showCite && <Source fonte={block.fonte} />}
      </div>
    );
  }

  const tone = ['positivo', 'negativo', 'orientacao', 'pergunta'].includes(block.tipo) ? block.tipo : 'texto';
  return (
    <div className={`nr-block nr-block-${block.tipo} nr-tone-${tone}`}>
      <h5 className="nr-block-title">
        {tone !== 'texto' && <Icon name={tone} />}
        {block.titulo}
        {SYSTEM_TYPES.has(block.tipo) && <span className="nr-tag">do sistema</span>}
      </h5>
      {block.tipo === 'pergunta' ? (
        <ul className="nr-questions">
          {lines.map(line => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      ) : (
        lines.map(line => (
          <p key={line} className="nr-text">
            {line}
          </p>
        ))
      )}
      {block.fonte && showCite && <Source fonte={block.fonte} />}
    </div>
  );
};

export const Item = ({ item }: { item: NumerologyReportItem }) => (
  <article className={`nr-item${item.numero !== null ? ' nr-item-with-badge' : ''}`}>
    {item.numero !== null && <NumberImage number={item.numero} className="nr-item-badge" />}
    <div className="nr-item-body">
      <h4 className="nr-item-title">{item.rotulo}</h4>
      {item.blocos.map((block, i) => (
        <Block
          key={`${block.tipo}-${i}`}
          block={block}
          showCite={!(item.blocos[i - 1]?.fonte && block.fonte && shortCite(item.blocos[i - 1].fonte!) === shortCite(block.fonte))}
        />
      ))}
    </div>
  </article>
);
