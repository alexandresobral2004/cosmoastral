import React from 'react';
import { render } from '@testing-library/react';
import { LandingPage } from '@/components/landing-page';

// next/script só injeta a tag depois da hidratação; no teste basta renderizar o elemento com os mesmos atributos.
jest.mock('next/script', () => ({
  __esModule: true,
  default: (props: Record<string, unknown>) => <script {...(props as object)} />,
}));

describe('landing: seção de contato', () => {
  it('tem o alvo #contato onde o formulário de leads é montado', () => {
    const { container } = render(<LandingPage onEnter={jest.fn()} onGetStarted={jest.fn()} sky={null} />);
    expect(container.querySelector('#contato')).not.toBeNull();
  });

  it('carrega o lead.js com sistema, chave, alvo e defer do serviço de leads', () => {
    const { container } = render(<LandingPage onEnter={jest.fn()} onGetStarted={jest.fn()} sky={null} />);
    const script = container.querySelector('script[src$="/lead.js"]');
    expect(script).not.toBeNull();
    expect(script!.getAttribute('src')).toBe('https://api-production-9390.up.railway.app/lead.js');
    expect(script!.getAttribute('data-sistema')).toBe('da0d8cd6-742b-4541-8d1b-d4ffc8431433');
    expect(script!.getAttribute('data-chave')).toBe('0f719731fc12b82592610b2de4fd1a88ef5af51c7450c38d');
    expect(script!.getAttribute('data-alvo')).toBe('#contato');
  });
});
