import type { ReactNode } from 'react';
import { InlineBold } from './inline-bold';
import { headingIcon } from './heading-icon';

/**
 * Renderiza o texto Markdown simples devolvido pela IA sem exibir os marcadores:
 * títulos (#, ##, ###, ####), listas (-, *, •, 1.) e **negrito**. Nada de HTML cru.
 */

type Block =
  | { kind: 'heading'; level: number; text: string }
  | { kind: 'list'; items: string[] }
  | { kind: 'paragraph'; text: string };

const HEADING = /^(#{1,6})\s+(.+?)\s*#*\s*$/;
const LIST_ITEM = /^\s*(?:[-*•]|\d+[.)])\s+(.+)$/;
const SEPARATOR = /^\s*(?:-{3,}|\*{3,}|_{3,})\s*$/;

export const parseAiText = (text: string): Block[] => {
  const blocks: Block[] = [];
  let paragraph: string[] = [];
  let list: string[] = [];

  const flushParagraph = () => {
    if (paragraph.length) blocks.push({ kind: 'paragraph', text: paragraph.join(' ') });
    paragraph = [];
  };
  const flushList = () => {
    if (list.length) blocks.push({ kind: 'list', items: list });
    list = [];
  };

  for (const rawLine of text.split('\n')) {
    const line = rawLine.trim();
    const heading = line.match(HEADING);
    const item = line.match(LIST_ITEM);

    if (!line || SEPARATOR.test(line)) {
      flushParagraph();
      flushList();
    } else if (heading) {
      flushParagraph();
      flushList();
      blocks.push({ kind: 'heading', level: heading[1].length, text: heading[2] });
    } else if (item) {
      flushParagraph();
      list.push(item[1]);
    } else {
      flushList();
      paragraph.push(line);
    }
  }
  flushParagraph();
  flushList();
  return blocks;
};

export const AiText = ({ text, className = '' }: { text: string; className?: string }): ReactNode => (
  <div className={`ai-text ${className}`.trim()}>
    {parseAiText(text).map((block, i) => {
      if (block.kind === 'heading') {
        return (
          <h4 key={i} className={`ai-text-heading ai-text-heading-${Math.min(block.level, 3)}`}>
            {headingIcon(block.text)}
            <InlineBold text={block.text} />
          </h4>
        );
      }
      if (block.kind === 'list') {
        return (
          <ul key={i} className="ai-text-list">
            {block.items.map((item, j) => (
              <li key={j} className="ai-text-list-item">
                <InlineBold text={item} />
              </li>
            ))}
          </ul>
        );
      }
      return (
        <p key={i} className="ai-text-paragraph">
          <InlineBold text={block.text} />
        </p>
      );
    })}
  </div>
);
