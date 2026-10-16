import React from 'react';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';

const downloadChart = jest.fn();
jest.mock('@/utils/download-chart', () => ({ downloadChart: (...a: unknown[]) => downloadChart(...a) }));
jest.mock('../../src/utils/download-chart', () => ({ downloadChart: (...a: unknown[]) => downloadChart(...a) }));

import { ChartDetails, headerFromUser } from '@/components/chart-details';
import { referenceChart } from '../../test-support/reference-chart';

const user = { name: 'Felipe Ribeiro Rocha', birthDate: new Date(2017, 8, 8), birthPlace: 'Sobral (Ceará), BRA' };

beforeEach(() => jest.clearAllMocks());

describe('ChartDetails', () => {
  it('mostra a tabela de posições com graus, minutos e segundos e a casa', () => {
    render(<ChartDetails data={referenceChart} userData={user} />);
    const positions = within(screen.getAllByRole('table')[0]);
    expect(positions.getByRole('row', { name: /Sol 16 Vir/ })).toHaveTextContent('16 Vir 08′19″');
    expect(positions.getByRole('row', { name: /Netuno/ })).toHaveTextContent('12 Pei 45′29″r retrógrado');
    expect(positions.getByRole('row', { name: /Ascendente/ })).toHaveTextContent('21 Sag 49′');
    expect(positions.getByRole('row', { name: /Meio do Céu/ })).toHaveTextContent('18 Vir 35′');
    expect(within(positions.getByRole('row', { name: /Sol 16 Vir/ })).getAllByRole('cell')[1]).toHaveTextContent('9'); // casa 9
  });

  it('mostra cabeçalho técnico: método, UT, tempo sideral e coordenadas', () => {
    render(<ChartDetails data={referenceChart} userData={user} />);
    const meta = screen.getByText(/Placidus · hora local 11:48/);
    expect(meta).toHaveTextContent('UT 14:48');
    expect(meta).toHaveTextContent('tempo sideral 11:18:01');
    expect(meta).toHaveTextContent("40w20'59, 3s41'10");
  });

  it('quadro de elementos e modalidades coloca cada astro na célula certa', () => {
    render(<ChartDetails data={referenceChart} userData={user} />);
    const terra = screen.getByRole('row', { name: /^Terra/ });
    expect(within(terra).getByTitle('Sol')).toBeInTheDocument(); // Sol em Virgem: terra mutável
    const fogo = screen.getByRole('row', { name: /^Fogo/ });
    expect(within(fogo).getByTitle('Lua')).toBeInTheDocument(); // Lua em Áries: fogo cardinal
  });

  it('explica cada elemento e cada modalidade e conta os astros de cada um', () => {
    const { container } = render(<ChartDetails data={referenceChart} userData={user} />);
    for (const trecho of [/Energia, entusiasmo e iniciativa/, /Praticidade e constância/, /Ideias, conversa e curiosidade/,
      /Emoção e sensibilidade/, /Dá o primeiro passo/, /Sustenta e persiste/, /Adapta-se e ajusta/]) {
      expect(screen.getByText(trecho)).toBeInTheDocument();
    }
    const glyphs = container.querySelectorAll('.cd-em .cd-glyph').length;
    const elementos = Array.from(container.querySelectorAll('.cd-tiles'))[0].querySelectorAll('dt .cd-count');
    const modalidades = Array.from(container.querySelectorAll('.cd-tiles'))[1].querySelectorAll('dt .cd-count');
    const total = (list: NodeListOf<Element>) => Array.from(list).reduce((n, el) => n + Number(el.textContent?.match(/\d+/)?.[0] ?? 0), 0);
    expect(elementos).toHaveLength(4);
    expect(modalidades).toHaveLength(3);
    expect(total(elementos)).toBe(glyphs);
    expect(total(modalidades)).toBe(glyphs);
  });

  it('grade de aspectos mostra distância e A/S, com texto acessível', () => {
    render(<ChartDetails data={referenceChart} userData={user} />);
    const grid = screen.getByRole('table', { name: /Grade de aspectos/ });
    expect(within(grid).getAllByText(/Quadratura entre|Trígono entre|Oposição entre|Conjunção entre|Sextil entre/).length)
      .toBe(referenceChart.aspects.length);
    expect(grid.textContent).toMatch(/\d°\d{2}′ A/);
    expect(grid.textContent).toMatch(/\d°\d{2}′ S/);
  });

  it('botões baixam PNG, PDF e SVG com o nome do usuário e o cabeçalho', async () => {
    downloadChart.mockResolvedValue(undefined);
    render(<ChartDetails data={referenceChart} userData={user} />);
    fireEvent.click(screen.getByRole('button', { name: 'PNG' }));
    await waitFor(() => expect(downloadChart).toHaveBeenCalledTimes(1));
    const [format, data, header, base] = downloadChart.mock.calls[0];
    expect(format).toBe('png');
    expect(data).toBe(referenceChart);
    expect(header).toMatchObject({ name: 'Felipe Ribeiro Rocha', placeLabel: 'Sobral (Ceará), BRA' });
    expect(base).toBe('mapa-natal-felipe-ribeiro-rocha');
    await waitFor(() => expect(screen.getByRole('button', { name: 'PDF' })).not.toBeDisabled());
    fireEvent.click(screen.getByRole('button', { name: 'PDF' }));
    await waitFor(() => expect(downloadChart).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(screen.getByRole('button', { name: 'SVG' })).not.toBeDisabled());
    fireEvent.click(screen.getByRole('button', { name: 'SVG' }));
    await waitFor(() => expect(downloadChart).toHaveBeenCalledTimes(3));
    expect(downloadChart.mock.calls.map((c) => c[0])).toEqual(['png', 'pdf', 'svg']);
  });

  it('desativa os botões enquanto gera e mostra erro se falhar', async () => {
    let reject: (e: Error) => void = () => {};
    downloadChart.mockReturnValue(new Promise((_, rej) => { reject = rej; }));
    render(<ChartDetails data={referenceChart} userData={user} />);
    fireEvent.click(screen.getByRole('button', { name: 'PNG' }));
    expect(screen.getByRole('button', { name: 'Gerando…' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'PDF' })).toBeDisabled();
    reject(new Error('Não foi possível gerar o PNG.'));
    expect(await screen.findByRole('alert')).toHaveTextContent('Não foi possível gerar o PNG.');
    expect(screen.getByRole('button', { name: 'PNG' })).not.toBeDisabled();
  });
});

describe('headerFromUser', () => {
  it('monta data e local legíveis e tolera dados ausentes', () => {
    const h = headerFromUser(user);
    expect(h.dateLabel).toMatch(/2017/);
    expect(h.dateLabel).toMatch(/setembro/);
    expect(headerFromUser(undefined)).toEqual({ name: undefined, dateLabel: undefined, placeLabel: undefined });
    expect(headerFromUser({ name: 'A', birthDate: 'lixo' }).dateLabel).toBeUndefined();
  });
});
