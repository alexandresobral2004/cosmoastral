import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MiniMapForm } from '@/components/mini-map-form';

jest.mock('@/components/location-autocomplete', () => ({ LocationAutocomplete: () => <input aria-label="cidade" /> }));
jest.mock('@/lib/analytics', () => ({ track: jest.fn() }));

const CONTA = { a: 7, b: 4, op: '+', token: 'tok.123.abc' };
/** Primeira chamada = conta; as seguintes = envio do pedido. */
const mockApi = (post: object) => jest.fn().mockImplementation((url: string) =>
  Promise.resolve(url.endsWith('/challenge') ? { ok: true, json: async () => CONTA } : post));

const fill = (label: RegExp, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });

describe('MiniMapForm (numerologia)', () => {
  afterEach(() => jest.restoreAllMocks());

  it('envia o pedido, com o consentimento desmarcado, e pede a confirmação do e-mail', async () => {
    const fetchMock = mockApi({ ok: true, json: async () => ({}) });
    global.fetch = fetchMock as unknown as typeof fetch;
    render(<MiniMapForm kind="numerology" source="blog-teste" />);
    await screen.findByText(/7 \+ 4/);
    fill(/Verificação/, '11');
    fill(/Nome/, 'Maria da Silva');
    fill(/E-mail/, 'maria@exemplo.com');
    fill(/Data de nascimento/, '1990-05-17');
    fireEvent.submit(screen.getByRole('button', { name: /receber meu mini mapa/i }).closest('form')!);
    await waitFor(() => expect(screen.getByText(/confirme seu e-mail/i)).toBeInTheDocument());
    const [url, init] = fetchMock.mock.calls.find(([u]: [string]) => !u.endsWith('/challenge'))!;
    expect(url).toBe('/api/readings/numerology');
    expect(JSON.parse(init.body)).toMatchObject({ name: 'Maria da Silva', marketing_consent: false, source: 'blog-teste',
      challenge_token: 'tok.123.abc', challenge_answer: 11 });
  });

  it('registra o evento mini_mapa_enviado com a origem quando o pedido é aceito', async () => {
    const { track } = jest.requireMock('@/lib/analytics');
    global.fetch = mockApi({ ok: true, json: async () => ({}) }) as unknown as typeof fetch;
    render(<MiniMapForm kind="numerology" source="blog-teste" />);
    await screen.findByText(/7 \+ 4/);
    fill(/Verificação/, '11');
    fill(/Nome/, 'Maria da Silva');
    fill(/E-mail/, 'maria@exemplo.com');
    fill(/Data de nascimento/, '1990-05-17');
    fireEvent.submit(screen.getByRole('button', { name: /receber meu mini mapa/i }).closest('form')!);
    await waitFor(() => expect(screen.getByText(/confirme seu e-mail/i)).toBeInTheDocument());
    expect(track).toHaveBeenCalledWith('mini_mapa_enviado', { kind: 'numerology', source: 'blog-teste' });
    expect(JSON.stringify(track.mock.calls)).not.toContain('maria@exemplo.com');
  });

  it('mostra a mensagem do servidor quando o pedido é recusado', async () => {
    const fetchMock = mockApi({ ok: false, json: async () => ({ detail: 'Você quis dizer @gmail.com?' }) });
    global.fetch = fetchMock as unknown as typeof fetch;
    render(<MiniMapForm kind="numerology" source="blog-teste" />);
    await screen.findByText(/7 \+ 4/);
    fill(/Verificação/, '11');
    fill(/Nome/, 'Maria');
    fill(/E-mail/, 'maria@gmial.com');
    fill(/Data de nascimento/, '1990-05-17');
    fireEvent.submit(screen.getByRole('button', { name: /receber meu mini mapa/i }).closest('form')!);
    expect(await screen.findByRole('alert')).toHaveTextContent('@gmail.com');
    // a conta é de uso único: depois da recusa o formulário pede uma nova
    await waitFor(() => expect(fetchMock.mock.calls.filter(([u]: [string]) => u.endsWith('/challenge'))).toHaveLength(2));
  });
});
