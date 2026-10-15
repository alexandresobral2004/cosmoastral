import React, { useState } from 'react';
import { IMAGE_NUMBERS } from './report-meta';

interface NumberImageProps {
  number: number | null;
  className?: string;
}

/** Imagem simbólica do número; sem imagem (ou se falhar), mostra só o numeral. */
export const NumberImage = ({ number, className = '' }: NumberImageProps) => {
  const [failed, setFailed] = useState(false);
  const hasImage = number !== null && IMAGE_NUMBERS.includes(number) && !failed;
  return (
    <span className={`nr-numimg ${className}`.trim()} aria-hidden="true">
      {hasImage && (
        <img
          src={`/numerologia/n${number}.jpg`}
          alt=""
          loading="lazy"
          decoding="async"
          onError={() => setFailed(true)}
        />
      )}
      <span className="nr-numimg-numeral">{number}</span>
    </span>
  );
};
