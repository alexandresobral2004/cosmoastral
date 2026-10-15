import React from 'react';
import { render, screen } from '@testing-library/react';
import { AiText, parseAiText } from '@/components/ui/ai-text';

const sample = `### Sol em Libra
Libra é um signo de **ar**, regido por Vênus.

### Casa 8
- tema um
- tema **dois**

### Interpretação da combinação`;

describe('AiText', () => {
  it('transforma ### em títulos sem mostrar os marcadores', () => {
    render(<AiText text={sample} />);
    expect(screen.getByRole('heading', { name: 'Sol em Libra' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Casa 8' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Interpretação da combinação' })).toBeInTheDocument();
    expect(document.body.textContent).not.toContain('#');
  });

  it('renderiza negrito e listas', () => {
    const { container } = render(<AiText text={sample} />);
    expect(container.querySelectorAll('strong')).toHaveLength(2);
    expect(container.querySelectorAll('li')).toHaveLength(2);
  });

  it('separa blocos e níveis de título', () => {
    expect(parseAiText('# A\n\ntexto\nmais texto')).toEqual([
      { kind: 'heading', level: 1, text: 'A' },
      { kind: 'paragraph', text: 'texto mais texto' },
    ]);
  });
});
