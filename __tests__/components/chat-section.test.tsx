import React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ChatSection } from '@/components/dashboard-sections/chat-section';
import { apiService } from '@/services/api';
import { ApiError } from '@/services/api/http-client';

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

it('falha de rede mostra frase clara, não o texto técnico do navegador', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(new TypeError('Failed to fetch'));
  open();
  await userEvent.type(await screen.findByLabelText('Sua pergunta'), 'Oi{Enter}');

  const alerta = await screen.findByRole('alert');
  expect(alerta).toHaveTextContent('Não foi possível enviar agora. Tente de novo.');
  expect(alerta).not.toHaveTextContent('Failed to fetch');
  expect(screen.getByLabelText('Sua pergunta')).toHaveValue('Oi');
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

const enviaOi = async () => {
  await userEvent.type(await screen.findByLabelText('Sua pergunta'), 'Oi{Enter}');
};

it('cota esgotada trava a caixa, mostra a data de renovação e guarda a pergunta', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(
    new ApiError('Você usou todas as perguntas deste mês. Elas voltam em 01/11.', 429, 'chat_quota_exhausted'));
  open();
  await enviaOi();

  expect(await screen.findByRole('alert')).toHaveTextContent('Elas voltam em 01/11.');
  expect(screen.getByText('Você usou todas as perguntas deste mês.')).toBeInTheDocument();
  expect(screen.getByLabelText('Sua pergunta')).toBeDisabled();
  expect(screen.getByLabelText('Sua pergunta')).toHaveValue('Oi');
});

it('limite por minuto pede para aguardar alguns segundos e devolve a pergunta para a caixa', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(new ApiError('Muitas requisições.', 429, 'chat_rate_limited'));
  open();
  await enviaOi();

  expect(await screen.findByRole('alert')).toHaveTextContent('Aguarde alguns segundos antes de enviar outra pergunta.');
  expect(screen.getByLabelText('Sua pergunta')).toBeEnabled();
  expect(screen.getByLabelText('Sua pergunta')).toHaveValue('Oi');
});

it('plano que não inclui o chat mostra o convite quando o envio é recusado por isso', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(new ApiError('O chat faz parte do plano Mestre.', 403, 'chat_plan_required'));
  open();
  await enviaOi();

  expect(await screen.findByRole('heading', { name: 'O chat faz parte do plano Mestre' })).toBeInTheDocument();
  expect(screen.queryByLabelText('Sua pergunta')).not.toBeInTheDocument();
});

it('IA indisponível (503) pede nova tentativa e guarda a pergunta', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockRejectedValue(new ApiError('A IA não respondeu agora.', 503, 'chat_ai_unavailable'));
  open();
  await enviaOi();

  expect(await screen.findByRole('alert')).toHaveTextContent('Tente de novo em instantes.');
  expect(screen.getByLabelText('Sua pergunta')).toHaveValue('Oi');
  expect(screen.getByRole('button', { name: 'Tentar de novo' })).toBeInTheDocument();
});

it.each(['sem_fonte', 'segura'] as const)('resposta não contada (%s) avisa que não entrou na cota', async (motivo) => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockResolvedValue(answer({ contada: false, motivo, usadas: 1, restantes: 299, fontes: [] }));
  open();
  await enviaOi();

  const log = await screen.findByRole('log', { name: 'Conversa' });
  expect(await within(log).findByText('Esta resposta não foi contada na sua cota.')).toBeInTheDocument();
});

it('resposta contada não mostra o aviso de cota', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockResolvedValue(answer());
  open();
  await enviaOi();

  const log = await screen.findByRole('log', { name: 'Conversa' });
  expect(await within(log).findByText(/Seu Sol em Touro mostra firmeza/)).toBeInTheDocument();
  expect(screen.queryByText('Esta resposta não foi contada na sua cota.')).toBeNull();
});

it('administrador sem limite vê "Sem limite" e continua podendo perguntar', async () => {
  api.getChatHistory.mockResolvedValue(history({ limite: null, restantes: null, usadas: 500 }));
  open();

  expect(await screen.findByText('Sem limite de perguntas este mês.')).toBeInTheDocument();
  expect(screen.getByLabelText('Sua pergunta')).toBeEnabled();
  expect(screen.queryByText(/Você usou todas/)).toBeNull();
});

it('oferece perguntas gerais de astrologia e numerologia, além das pessoais', async () => {
  api.getChatHistory.mockResolvedValue(history());
  open();

  expect(await screen.findByRole('button', { name: 'O que é a Casa 8?' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Como se calcula o número de expressão?' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'O que significa Lua minguante?' })).toBeInTheDocument();
});

it('pergunta fora do tema mostra a recusa e avisa que não entrou na cota', async () => {
  api.getChatHistory.mockResolvedValue(history());
  api.sendChatMessage.mockResolvedValue(answer({ answer: '', fontes: [], contada: false, motivo: 'fora_do_tema', usadas: 1, restantes: 299 }));
  open();

  await userEvent.type(await screen.findByLabelText('Sua pergunta'), 'Qual a capital da França?{Enter}');

  const log = await screen.findByRole('log', { name: 'Conversa' });
  expect(await within(log).findByText(/Só respondo sobre astrologia e numerologia/)).toBeInTheDocument();
  expect(within(log).getByText('Essa pergunta não é sobre astrologia ou numerologia, então não entrou na sua cota.')).toBeInTheDocument();
  expect(screen.getByText('Restam 299 perguntas este mês.')).toBeInTheDocument();
});

it('tira marcadores em lista ou intervalo da resposta e mantém a quebra de linha', async () => {
  api.getChatHistory.mockResolvedValue(history({ mensagens: [
    { id: 1, role: 'assistant', content: 'Primeira linha [F1, F2].\nSegunda [F1-F3] fim.', fontes: [] },
  ] }));
  open();

  const log = await screen.findByRole('log', { name: 'Conversa' });
  const texto = await within(log).findByText(/Primeira linha/);
  expect(texto.textContent).toBe('Primeira linha.\nSegunda fim.');
});
