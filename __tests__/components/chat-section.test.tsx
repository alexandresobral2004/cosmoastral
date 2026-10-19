import React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ChatSection } from '@/components/dashboard-sections/chat-section';
import { apiService } from '@/services/api';

jest.mock('@/services/api', () => ({
  apiService: { getChatHistory: jest.fn(), sendChatMessage: jest.fn(), clearChatHistory: jest.fn() },
}));

const api = apiService as unknown as Record<'getChatHistory' | 'sendChatMessage' | 'clearChatHistory', jest.Mock>;

const limits = { plano: 'mestre', habilitado: true, limite: 300, usadas: 1, restantes: 299, renova_em: '2026-11-01T00:00:00+00:00' };
const history = (over = {}) => ({ ...limits, mensagens: [], ...over });
const answer = (over = {}) => ({ ...limits, usadas: 2, restantes: 298, answer: 'Seu Sol em Touro mostra firmeza [F1].',
  fontes: [{ id: 'F1', obra: 'Woolfolk - The Only Astrology Book', pagina: '120' }], contada: true, ...over });

const open = () => render(<ChatSection onBack={() => {}} />);

beforeEach(() => jest.resetAllMocks());

it('mostra quantas perguntas restam e ideias de pergunta quando a conversa está vazia', async () => {
  api.getChatHistory.mockResolvedValue(history());
  open();
  expect(await screen.findByText('Restam 299 perguntas este mês.')).toBeInTheDocument();
  expect(screen.getAllByRole('button', { name: /pontos fortes|Caminho do Destino|ano pessoal|Ascendente/i })).toHaveLength(4);
});

it('tocar em uma ideia envia a pergunta, mostra a resposta sem marcadores nem obras e atualiza o que resta', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockResolvedValue(answer());
  open();

  await userEvent.click(await screen.findByRole('button', { name: 'Como está o meu ano pessoal?' }));

  expect(api.sendChatMessage).toHaveBeenCalledWith('Como está o meu ano pessoal?');
  const log = await screen.findByRole('log', { name: 'Conversa' });
  expect(within(log).getByText('Como está o meu ano pessoal?')).toBeInTheDocument();
  expect(await within(log).findByText(/Seu Sol em Touro mostra firmeza/)).toBeInTheDocument();
  expect(within(log).getByText('Seu Sol em Touro mostra firmeza.')).toBeInTheDocument();
  expect(within(log).queryByText(/\[F1\]/)).toBeNull();
  expect(within(log).queryByText(/Fontes/)).toBeNull();
  expect(within(log).queryByText(/Woolfolk/)).toBeNull();
  expect(screen.getByText('Restam 298 perguntas este mês.')).toBeInTheDocument();
});

it('Enter envia, Shift+Enter não, e o botão só habilita com texto', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockResolvedValue(answer());
  open();
  const send = await screen.findByRole('button', { name: 'Enviar pergunta' });
  expect(send).toBeDisabled();

  const box = screen.getByLabelText('Sua pergunta');
  await userEvent.type(box, 'Quem sou eu?{Shift>}{Enter}{/Shift}');
  expect(api.sendChatMessage).not.toHaveBeenCalled();
  expect(send).toBeEnabled();
  await userEvent.type(box, '{Enter}');
  await waitFor(() => expect(api.sendChatMessage).toHaveBeenCalledTimes(1));
  expect(api.sendChatMessage.mock.calls[0][0]).toBe('Quem sou eu?');
  await waitFor(() => expect(box).toHaveValue(''));
});

it('se o envio falha, mostra o motivo e devolve a pergunta para a caixa', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(new Error('Muitas requisições. Aguarde um instante e tente novamente.'));
  open();
  await userEvent.type(await screen.findByLabelText('Sua pergunta'), 'Oi{Enter}');

  expect(await screen.findByRole('alert')).toHaveTextContent('Muitas requisições');
  expect(screen.getByLabelText('Sua pergunta')).toHaveValue('Oi');
  expect(screen.queryByRole('log')).not.toBeInTheDocument();
});

it('sem o plano Mestre mostra o convite e não deixa perguntar', async () => {
  api.getChatHistory.mockResolvedValue(history({ plano: 'completo', habilitado: false, limite: 0, restantes: 0 }));
  open();
  expect(await screen.findByRole('heading', { name: 'O chat faz parte do plano Mestre' })).toBeInTheDocument();
  expect(screen.queryByLabelText('Sua pergunta')).not.toBeInTheDocument();
  expect(api.sendChatMessage).not.toHaveBeenCalled();
});

it('com a cota zerada avisa e bloqueia o campo', async () => {
  api.getChatHistory.mockResolvedValue(history({ usadas: 300, restantes: 0 }));
  open();
  expect(await screen.findByText('Você usou todas as perguntas deste mês.')).toBeInTheDocument();
  expect(screen.getByLabelText('Sua pergunta')).toBeDisabled();
  expect(screen.getByRole('button', { name: 'Enviar pergunta' })).toBeDisabled();
});

it('carrega a conversa salva e limpa só depois de confirmar', async () => {
  api.getChatHistory.mockResolvedValue(history({ mensagens: [
    { id: 1, role: 'user', content: 'Oi', fontes: [] }, { id: 2, role: 'assistant', content: 'Olá!', fontes: [] }] }));
  api.clearChatHistory.mockResolvedValue({ ok: true });
  open();

  expect(await screen.findByText('Olá!')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Limpar conversa' }));
  expect(api.clearChatHistory).not.toHaveBeenCalled();
  await userEvent.click(screen.getByRole('button', { name: 'Toque de novo para apagar' }));
  await waitFor(() => expect(api.clearChatHistory).toHaveBeenCalled());
  expect(await screen.findByText(/Toque em uma ideia/)).toBeInTheDocument();
});

it('se não consegue abrir, oferece tentar de novo', async () => {
  api.getChatHistory.mockRejectedValueOnce(new Error('falhou')).mockResolvedValueOnce(history());
  open();
  await userEvent.click(await screen.findByRole('button', { name: 'Tentar de novo' }));
  expect(await screen.findByText('Restam 299 perguntas este mês.')).toBeInTheDocument();
});
