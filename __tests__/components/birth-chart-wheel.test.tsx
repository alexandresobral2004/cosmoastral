import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BirthChartWheel } from '@/components/birth-chart-wheel';
import { apiService } from '@/services/api';

jest.mock('@/components/chart-details', () => ({ ChartDetails: () => null })); // tem testes próprios

jest.mock('@/services/api', () => ({
  apiService: { getBirthChartWheel: jest.fn() },
}));

const wheel = {
  house_system: 'Placidus',
  ascendant: 178.7,
  midheaven: 89.1,
  houses: Array.from({ length: 12 }, (_, i) => (178.7 + i * 30) % 360),
  planets: [
    { key: 'sun', name: 'Sol', longitude: 54.6, sign: 'Touro', degree: 24.6, house: 8, retrograde: false },
    { key: 'moon', name: 'Lua', longitude: 299.9, sign: 'Capricórnio', degree: 29.9, house: 5, retrograde: false },
    { key: 'saturn', name: 'Saturno', longitude: 55.5, sign: 'Touro', degree: 25.5, house: 8, retrograde: true },
  ],
  aspects: [{ planet1: 'sun', planet2: 'saturn', type: 'conjunction', orb: 0.9 }],
};

describe('BirthChartWheel', () => {
  it('mostra o estado de carregamento antes dos dados', () => {
    (apiService.getBirthChartWheel as jest.Mock).mockReturnValue(new Promise(() => {}));
    render(<BirthChartWheel />);
    expect(screen.getByText('Calculando mapa…')).toBeInTheDocument();
  });

  it('desenha planetas, casas e aspectos reais devolvidos pela API', async () => {
    (apiService.getBirthChartWheel as jest.Mock).mockResolvedValue(wheel);
    const { container } = render(<BirthChartWheel />);
    await waitFor(() => expect(screen.queryByText('Calculando mapa…')).not.toBeInTheDocument());
    expect(screen.getByText('☉')).toBeInTheDocument();
    expect(screen.getByText('☽')).toBeInTheDocument();
    expect(screen.getByText('ASC')).toBeInTheDocument();
    expect(screen.getByText('MC')).toBeInTheDocument();
    expect(screen.getByText('12')).toBeInTheDocument();
    expect(screen.getByText('R')).toBeInTheDocument(); // Saturno retrógrado
    expect(container.querySelectorAll('svg line[stroke-dasharray], svg line[opacity="0.7"]').length).toBe(1);
  });

  it('não desenha planetas quando a API não devolve dados', async () => {
    (apiService.getBirthChartWheel as jest.Mock).mockResolvedValue(null);
    render(<BirthChartWheel />);
    await waitFor(() => expect(apiService.getBirthChartWheel).toHaveBeenCalled());
    expect(screen.queryByText('☉')).not.toBeInTheDocument();
  });
});
