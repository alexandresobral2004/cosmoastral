import React from 'react';
import { render, screen, within } from '@testing-library/react';
import { Grade } from '@/components/numerology/grade';
import type { NumerologyGrade } from '@/services/api';

const grade: NumerologyGrade = {
  vibracoes: [
    { rotulo: 'Alma', cadeia: [46, 19, 10, 1] },
    { rotulo: 'Personalidade', cadeia: [84, 21, 3] },
    { rotulo: 'Caminho de Vida', cadeia: [49, 13, 4] },
  ],
  carmicos: { '13': ['Caminho do Destino'], '19': ['Motivação'] },
  licoes_carmicas: [2, 7],
  ocorrencias: { '1': 8, '2': 0, '3': 5, '4': 1, '5': 4, '6': 5, '7': 0, '8': 1, '9': 5 },
  realizacoes: [
    { number: 3, start_age: 0, end_age: 32, start_year: 1981, end_year: 2013 },
    { number: 3, start_age: 33, end_age: 41, start_year: 2014, end_year: 2022 },
    { number: 6, start_age: 42, end_age: 50, start_year: 2023, end_year: 2031 },
    { number: 2, start_age: 51, end_age: 59, start_year: 2032, end_year: 2040 },
  ],
  desafios: [1, 1, 0, 0],
  progressao: [2024, 2025, 2026, 2027, 2028].map((year, i) => ({
    year, physical_age: 43 + i, personal_year: 2 + i, letter_transit: { letter: i === 0 ? 'A' : 'L', number: i === 0 ? 1 : 3 },
  })),
  maturidade: 8,
  base: [1, 2, 1],
  ano_atual: 2026,
};

describe('Grade', () => {
  it('mostra as cadeias de redução, os cármicos com a origem e a maturidade', () => {
    render(<Grade grade={grade} />);
    expect(screen.getByRole('heading', { name: /seu mapa em grade/i })).toBeInTheDocument();
    expect(screen.getByText('46 → 19 → 10 → 1')).toBeInTheDocument();
    expect(screen.getByText('49 → 13 → 4')).toBeInTheDocument();
    expect(screen.getByText('13 · Caminho do Destino')).toBeInTheDocument();
    expect(screen.getByText('19 · Motivação')).toBeInTheDocument();
    expect(screen.getByText('2, 7')).toBeInTheDocument();
    expect(screen.getByText(/O que esta parte mostra:/)).toBeInTheDocument();
  });

  it('mostra um ano por linha, com o ano atual em destaque e as letras do nome', () => {
    render(<Grade grade={grade} />);
    const table = screen.getAllByRole('table')[1];
    expect(within(table).getAllByRole('row')).toHaveLength(6); // cabeçalho + 5 anos: nada fica escondido por rolagem
    const atual = within(table).getByRole('rowheader', { name: /2026/ });
    expect(atual.closest('tr')).toHaveAttribute('data-now', 'true');
    expect(atual).toHaveTextContent('este ano');
    expect(within(table).getByRole('rowheader', { name: '2028' })).toBeInTheDocument();
    expect(within(table).getByText('L/3', { selector: 'tr[data-now] td' })).toBeInTheDocument();
    const bars = screen.getByRole('list', { name: /quantas letras do nome/i });
    expect(within(bars).getAllByRole('listitem')).toHaveLength(9);
  });

  it('explica em linguagem simples cada tabela, com os nomes que o relatório usa', () => {
    render(<Grade grade={{ ...grade, vibracoes: grade.vibracoes.map(v => ({ ...v, rotulo: v.rotulo })) }} />);
    expect(screen.getByText(/é a soma das vogais do nome/i)).toBeInTheDocument();
    expect(screen.getByText(/são totais 13, 14, 16 ou 19/i)).toBeInTheDocument();
    expect(screen.getByText(/são os números que faltam no seu nome/i)).toBeInTheDocument();
    expect(screen.getByText(/é a que você faz no ano/i)).toBeInTheDocument();
    expect(screen.getByText(/quanto maior a barra/i)).toBeInTheDocument();
  });

  it('descreve o losango em texto para quem não vê o desenho', () => {
    render(<Grade grade={grade} />);
    const svg = screen.getByRole('img', { name: /losango do mapa/i });
    expect(svg).toHaveAttribute('aria-label', expect.stringContaining('Realização 1: 3, até 32 anos · 2013'));
    expect(svg).toHaveAttribute('aria-label', expect.stringContaining('Realização 4: 2, a partir dos 51 anos · 2032'));
    expect(svg).toHaveAttribute('aria-label', expect.not.stringContaining('59'));
    expect(svg).toHaveAttribute('aria-label', expect.stringContaining('Desafios: 1, 1, 0, 0'));
  });

  it('explica cada círculo do losango com o cálculo e a idade, sem citar obras', () => {
    render(<Grade grade={grade} />);
    expect(screen.getByRole('list', { name: /legenda do losango/i })).toBeInTheDocument();
    const guia = screen.getByText('Como ler cada parte do losango').closest('details')!;
    const partes = within(guia).getAllByRole('heading', { level: 5 }).map(h => h.textContent);
    expect(partes).toEqual(['Mês, dia e ano de nascimento', '1ª realização', '2ª realização', '3ª realização', '4ª realização',
      '1º desafio', '2º desafio', 'Desafio principal', '4º desafio (o de baixo)']);
    expect(within(guia).getAllByText(/idade 36 menos o seu Caminho do Destino/).length).toBeGreaterThan(0);
    expect(within(guia).queryByText(/Fonte:/)).toBeNull();
    expect(within(guia).queryByText(/Roberto Machado/)).toBeNull();
    expect(within(guia).getByText(/as escolas de numerologia não concordam em tudo/i)).toBeInTheDocument();
  });

  it('toda citação do losango é curta e tem obra e página', () => {
    const { partes } = require('../../src/content/numerologia/losango.json');
    for (const parte of partes) {
      expect(parte.fontes.length).toBeGreaterThan(0);
      for (const f of parte.fontes) {
        expect(f.citacao.split(/\s+/).length).toBeLessThanOrEqual(15);
        expect(f.obra && f.pagina && f.quem).toBeTruthy();
      }
    }
  });

  it('lista a idade em que cada realização começa e termina, fora do desenho', () => {
    render(<Grade grade={grade} />);
    const lista = screen.getByRole('list', { name: /idades das realizações/i });
    const itens = within(lista).getAllByRole('listitem').map(li => li.textContent);
    expect(itens[0]).toContain('1ª realização');
    expect(itens[0]).toContain('dos 0 aos 32 anos (1981 a 2013)');
    expect(itens[3]).toContain('a partir dos 51 anos (2032), até o fim da vida');
  });
});
