import React from 'react';
import { TextEncoder, TextDecoder } from 'util';

// o renderizador de servidor do React precisa disto no ambiente de teste
(global as any).TextEncoder = (global as any).TextEncoder ?? TextEncoder;
(global as any).TextDecoder = (global as any).TextDecoder ?? TextDecoder;

// eslint-disable-next-line @typescript-eslint/no-var-requires
const { renderToStaticMarkup } = require('react-dom/server');
import { ChartSheetSvg, SHEET_HEIGHT, SHEET_WIDTH } from '@/components/chart-sheet-svg';
import { printPalette } from '@/components/chart-wheel-svg';
import { buildChartSvg, downloadBlob, downloadChart } from '@/utils/download-chart';
import { referenceChart } from '../../test-support/reference-chart';

const header = { name: 'Felipe Ribeiro Rocha', dateLabel: 'sex., 8 de setembro de 2017', placeLabel: 'Sobral (Ceará), BRA' };

describe('folha do mapa natal (arquivo baixado)', () => {
  let svg = '';
  beforeAll(async () => {
    // o React escreve ' como &#x27; (válido em XML); comparamos o texto já decodificado
    svg = (await buildChartSvg(referenceChart, header)).replace(/&#x27;/g, "'");
  });

  it('traz cabeçalho, tempos e método como no mapa impresso', () => {
    expect(svg.startsWith('<?xml')).toBe(true);
    expect(svg).toContain('xmlns="http://www.w3.org/2000/svg"');
    expect(svg).toContain(`width="${SHEET_WIDTH}"`);
    expect(svg).toContain(`height="${SHEET_HEIGHT}"`);
    for (const t of ['Felipe Ribeiro Rocha', 'sex., 8 de setembro de 2017', 'Sobral (Ceará), BRA',
      'Horas: 11:48', 'Tempo Univ.: 14:48', 'Tempo Sid.: 11:18:01', 'Método: Placidus',
      'Signo Solar: Virgem', 'Ascendente: Sagitário', "40w20'59", "3s41'10"]) {
      expect(svg).toContain(t);
    }
  });

  it('tem a tabela de posições igual à do Astro.com', () => {
    for (const t of ['16 Vir 08′19″', '15 Ári 13′15″', '29 Leã 08′47″', '16 Leã 06′45″', '2 Vir 02′37″',
      '28 Ári 00′33″r', '12 Pei 45′29″r', '16 Cap 57′14″r', '27 Pei 02′30″r', 'AC 21 Sag 49′', 'MC 18 Vir 35′']) {
      expect(svg).toContain(t);
    }
  });

  it('não usa variáveis de CSS: o arquivo precisa funcionar fora da página', () => {
    expect(svg).not.toContain('var(--');
    expect(svg).not.toContain('hsl(');
  });

  it('desenha a roda, a grade de aspectos (com A/S) e o quadro de elementos', () => {
    expect(svg).toContain('>ASC<');
    expect(svg).toMatch(/>A<\/text>/);
    expect(svg).toMatch(/>S<\/text>/);
    expect(svg).toContain('>Fo<');
    expect(svg).toContain('>Ág<');
    expect(svg.length).toBeGreaterThan(20000);
  });

  it('é determinístico (mesmo mapa, mesmo arquivo)', async () => {
    expect((await buildChartSvg(referenceChart, header)).replace(/&#x27;/g, "'")).toBe(svg);
    expect(renderToStaticMarkup(<ChartSheetSvg data={referenceChart} palette={printPalette} header={header} />)).toContain('Mapa natal');
  });

  it('sem cabeçalho de pessoa ainda renderiza', () => {
    const plain = renderToStaticMarkup(<ChartSheetSvg data={{ ...referenceChart, meta: undefined }} palette={printPalette} />);
    expect(plain).toContain('Mapa natal');
    expect(plain).not.toContain('Tempo Univ.');
  });
});

describe('download', () => {
  const realCreate = URL.createObjectURL;
  const realRevoke = URL.revokeObjectURL;
  beforeEach(() => {
    URL.createObjectURL = jest.fn(() => 'blob:fake');
    URL.revokeObjectURL = jest.fn();
  });
  afterEach(() => {
    URL.createObjectURL = realCreate;
    URL.revokeObjectURL = realRevoke;
    document.body.innerHTML = '';
  });

  it('downloadBlob cria um link com o nome do arquivo e clica nele', () => {
    const click = jest.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    downloadBlob(new Blob(['x'], { type: 'text/plain' }), 'mapa-natal-ana.svg');
    expect(click).toHaveBeenCalledTimes(1);
    expect(URL.createObjectURL).toHaveBeenCalled();
    click.mockRestore();
  });

  it('SVG: baixa o arquivo .svg com o conteúdo do mapa', async () => {
    let captured: Blob | null = null;
    let name = '';
    const click = jest.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function (this: HTMLAnchorElement) {
      name = this.download;
    });
    (URL.createObjectURL as jest.Mock).mockImplementation((b: Blob) => { captured = b; return 'blob:fake'; });
    await downloadChart('svg', referenceChart, header, 'mapa-natal-felipe');
    expect(name).toBe('mapa-natal-felipe.svg');
    expect(captured).not.toBeNull();
    expect(captured!.type).toContain('image/svg+xml');
    expect(captured!.size).toBeGreaterThan(20000);
    click.mockRestore();
  });
});
