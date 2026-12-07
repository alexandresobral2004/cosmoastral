import React, { useState } from 'react';
import { IMAGE_NUMBERS } from './report-meta';

interface NumberImageProps {
  number: number | null;
  /** 'badge' é o selo ao lado de cada item (fixo ao rolar no desktop). */
  variant?: 'default' | 'badge';
}

const BASE = 'inline-flex shrink-0 items-center justify-center overflow-hidden border border-accent/55 bg-[radial-gradient(circle_at_30%_30%,hsl(var(--primary)/0.4),hsl(var(--card)))] shadow-[0_0_0_4px_hsl(var(--accent)/0.1),0_8px_24px_rgba(0,0,0,0.25)]';
const SIZE = {
  default: 'relative h-24 w-24 rounded-full',
  badge: 'sticky top-[5.5rem] h-[5.5rem] w-[5.5rem] self-start rounded-[1.25rem] max-[720px]:relative max-[720px]:top-auto',
};
const NUMERAL = {
  default: 'text-[2.25rem]',
  badge: 'text-[2rem]',
};

/** Imagem simbólica do número; sem imagem (ou se falhar), mostra só o numeral. */
export const NumberImage = ({ number, variant = 'default' }: NumberImageProps) => {
  const [failed, setFailed] = useState(false);
  const hasImage = number !== null && IMAGE_NUMBERS.includes(number) && !failed;
  return (
    <span className={`${BASE} ${SIZE[variant]}`} aria-hidden="true">
      {hasImage && (
        <img
          src={`/numerologia/n${number}.jpg`}
          alt=""
          loading="lazy"
          decoding="async"
          onError={() => setFailed(true)}
          className="absolute inset-0 h-full w-full object-cover"
        />
      )}
      <span
        className={`relative z-[1] font-[var(--font-serif)] font-bold text-white [text-shadow:0_2px_14px_rgba(0,0,0,0.8)] ${NUMERAL[variant]}`}
      >
        {number}
      </span>
      {/* sombra escura sobre a imagem, para o numeral ler bem */}
      <span
        aria-hidden="true"
        className="absolute inset-0 bg-[radial-gradient(circle,rgba(8,6,20,0.15),rgba(8,6,20,0.6))]"
      />
    </span>
  );
};
