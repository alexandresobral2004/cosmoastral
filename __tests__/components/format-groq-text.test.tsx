import React from 'react';
import { render, screen } from '@testing-library/react';
import { formatGroqText } from '@/utils/formatGroqText';

const sample = `Interpretação da Revolução Solar
### Análise da Revolução Solar 2026
#### Dados do Mapa Natal
- Idade em 2026: 47 anos
- Signo Solar: Escorpião (Casa 4)
- Lua: Touro (Casa 10)

#### Dados da Revolução Solar 2026
- Ascendente: Câncer
- Lua: Leão na Casa 2

###Interpretação
O **Sol** na casa 4 pede recolhimento.`;

describe('formatGroqText', () => {
  it('não deixa cerquilhas no texto e vira títulos e listas', () => {
    const { container } = render(<>{formatGroqText(sample, 'pt')}</>);
    expect(document.body.textContent).not.toContain('#');
    expect(screen.getByRole('heading', { name: 'Dados do Mapa Natal' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Interpretação' })).toBeInTheDocument();
    expect(container.querySelectorAll('li')).toHaveLength(5);
    expect(container.querySelectorAll('strong')).toHaveLength(1);
  });

  it('põe um ícone em cada título', () => {
    const { container } = render(<>{formatGroqText(sample, 'pt')}</>);
    const titles = container.querySelectorAll('.ai-text-heading');
    expect(titles.length).toBeGreaterThan(0);
    titles.forEach((title) => expect(title.querySelector('.ai-text-heading-icon svg')).not.toBeNull());
  });
});
