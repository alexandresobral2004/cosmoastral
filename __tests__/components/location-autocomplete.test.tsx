import React, { useState } from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { LocationAutocomplete, LocationSelection } from '@/components/location-autocomplete';

const fortaleza = {
  display_name: 'Fortaleza, Região Geográfica Imediata de Fortaleza, Ceará, Região Nordeste, Brasil',
  lat: '-3.73',
  lon: '-38.52',
  address: { city: 'Fortaleza', state: 'Ceará', country: 'Brasil' },
};

const mockFetch = global.fetch as jest.Mock;

function Harness({ onSelect }: { onSelect: (s: LocationSelection) => void }) {
  const [value, setValue] = useState('');
  return (
    <LocationAutocomplete
      label="Cidade"
      value={value}
      onChange={setValue}
      onSelect={(s) => {
        // como os formulários fazem: o pai regrava o valor ao escolher
        setValue(s.displayName);
        onSelect(s);
      }}
    />
  );
}

describe('LocationAutocomplete', () => {
  beforeEach(() => {
    jest.useFakeTimers();
    mockFetch.mockReset();
    mockFetch.mockResolvedValue({ ok: true, json: async () => [fortaleza] });
  });
  afterEach(() => jest.useRealTimers());

  it('escolher a cidade uma vez basta: a lista não reabre nem busca de novo', async () => {
    const onSelect = jest.fn();
    render(<Harness onSelect={onSelect} />);

    fireEvent.change(screen.getByLabelText('Cidade'), { target: { value: 'Fortal' } });
    await act(async () => { jest.advanceTimersByTime(400); });
    const option = await screen.findByText('Fortaleza');
    fireEvent.click(option);

    expect(onSelect).toHaveBeenCalledTimes(1);
    expect(onSelect.mock.calls[0][0]).toMatchObject({ lat: -3.73, lon: -38.52, shortName: 'Fortaleza, Ceará, Brasil' });

    await act(async () => { jest.advanceTimersByTime(1000); });
    expect(mockFetch).toHaveBeenCalledTimes(1);
    expect(screen.queryByText('Fortaleza')).not.toBeInTheDocument();
  });

  it('Enter escolhe a primeira sugestão', async () => {
    const onSelect = jest.fn();
    render(<Harness onSelect={onSelect} />);
    const input = screen.getByLabelText('Cidade');

    fireEvent.change(input, { target: { value: 'Fortal' } });
    await act(async () => { jest.advanceTimersByTime(400); });
    await screen.findByText('Fortaleza');
    fireEvent.keyDown(input, { key: 'Enter' });

    expect(onSelect).toHaveBeenCalledTimes(1);
  });

  it('valor já salvo não abre a lista sozinho', async () => {
    render(<LocationAutocomplete label="Cidade" value="Fortaleza, Ceará, Brasil" onChange={jest.fn()} onSelect={jest.fn()} />);
    await act(async () => { jest.advanceTimersByTime(1000); });
    expect(mockFetch).not.toHaveBeenCalled();
  });
});
