import React from 'react';
import type { BirthChartWheelData } from '../services/api/types';
import { ChartSheetSvg, SHEET_HEIGHT, SHEET_WIDTH, type SheetHeader } from '../components/chart-sheet-svg';
import { printPalette } from '../components/chart-wheel-svg';

export type ChartFormat = 'png' | 'svg' | 'pdf';

/** SVG completo da folha, com cores fixas (abre em qualquer visualizador). O renderizador só é carregado na hora de baixar. */
export const buildChartSvg = async (data: BirthChartWheelData, header: SheetHeader): Promise<string> => {
  const { renderToStaticMarkup } = await import('react-dom/server');
  return '<?xml version="1.0" encoding="UTF-8"?>\n' +
    renderToStaticMarkup(<ChartSheetSvg data={data} palette={printPalette} header={header} />);
};

export const downloadBlob = (blob: Blob, filename: string): void => {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};

/** Desenha o SVG num canvas (fundo branco) e devolve o PNG. `scale` 2 deixa nítido em telas e impressão. */
export const svgToPngBlob = (svg: string, scale = 2): Promise<Blob> =>
  new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = SHEET_WIDTH * scale;
      canvas.height = SHEET_HEIGHT * scale;
      const ctx = canvas.getContext('2d');
      if (!ctx) return reject(new Error('Canvas indisponível neste navegador.'));
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
      canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('Não foi possível gerar o PNG.'))), 'image/png');
    };
    image.onerror = () => reject(new Error('Não foi possível desenhar o mapa.'));
    image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  });

const blobToDataUrl = (blob: Blob): Promise<string> =>
  new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(new Error('Falha ao ler a imagem.'));
    reader.readAsDataURL(blob);
  });

const pdfBlob = async (svg: string): Promise<Blob> => {
  const { jsPDF } = await import('jspdf');
  const png = await blobToDataUrl(await svgToPngBlob(svg, 2));
  const doc = new jsPDF({ orientation: 'landscape', unit: 'mm', format: 'a4' });
  const pageW = doc.internal.pageSize.getWidth();
  const pageH = doc.internal.pageSize.getHeight();
  const ratio = SHEET_WIDTH / SHEET_HEIGHT;
  let w = pageW - 10;
  let h = w / ratio;
  if (h > pageH - 10) {
    h = pageH - 10;
    w = h * ratio;
  }
  doc.addImage(png, 'PNG', (pageW - w) / 2, (pageH - h) / 2, w, h);
  return doc.output('blob');
};

/** Gera e baixa o mapa do usuário no formato pedido. */
export const downloadChart = async (
  format: ChartFormat, data: BirthChartWheelData, header: SheetHeader, baseName: string,
): Promise<void> => {
  const svg = await buildChartSvg(data, header);
  if (format === 'svg') return downloadBlob(new Blob([svg], { type: 'image/svg+xml;charset=utf-8' }), `${baseName}.svg`);
  if (format === 'png') return downloadBlob(await svgToPngBlob(svg), `${baseName}.png`);
  return downloadBlob(await pdfBlob(svg), `${baseName}.pdf`);
};
