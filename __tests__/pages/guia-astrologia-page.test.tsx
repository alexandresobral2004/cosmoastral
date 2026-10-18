import React from 'react';
import { render, screen } from '@testing-library/react';
import GuiaAstrologiaPage, { generateMetadata, generateStaticParams } from '../../app/guia-astrologia/[slug]/page';
import GuiaAstrologiaIndice from '../../app/guia-astrologia/page';

jest.mock('next/navigation', () => ({ notFound: () => { throw new Error('NEXT_NOT_FOUND'); } }));

it('página do ascendente mostra resumo, aspas, fonte com página e link para a original', () => {
  render(<GuiaAstrologiaPage params={{ slug: 'ascendente-em-aquario' }} />);
  expect(screen.getByRole('heading', { level: 1, name: /Ascendente em Aquário/ })).toBeInTheDocument();
  expect(screen.getByText(/Fonte: Joanna Martine Woolfolk/)).toHaveTextContent('p. 234');
  const link = screen.getByRole('link', { name: 'ver a página original' });
  expect(link).toHaveAttribute('href', expect.stringMatching(/^https:\/\/cafeastrology\.com\/aquarius_ascendantrisingsign/));
  expect(link).toHaveAttribute('rel', expect.stringContaining('noopener'));
  expect(screen.getByText(/Astrologia é uma tradição interpretativa, não ciência/)).toBeInTheDocument();
});

it('slug inexistente dá 404', () => {
  expect(() => render(<GuiaAstrologiaPage params={{ slug: 'nada' }} />)).toThrow('NEXT_NOT_FOUND');
});

it('metadados: título, canonical e noindex só no inexistente', () => {
  const m = generateMetadata({ params: { slug: 'sol-na-casa-10' } });
  expect(m.title).toMatch(/Sol na casa 10/);
  expect(m.alternates?.canonical).toBe('https://www.cosmoastral.com.br/guia-astrologia/sol-na-casa-10');
  expect(generateMetadata({ params: { slug: 'nada' } }).robots).toEqual({ index: false });
  expect(generateStaticParams()).toHaveLength(147);
});

it('índice lista os 12 signos e os 10 planetas', () => {
  render(<GuiaAstrologiaIndice />);
  expect(screen.getByRole('link', { name: 'Aquário' })).toHaveAttribute('href', '/guia-astrologia/ascendente-em-aquario');
  expect(screen.getByText('Plutão:')).toBeInTheDocument();
  expect(screen.getAllByRole('link', { name: '10' })).toHaveLength(10);
});
