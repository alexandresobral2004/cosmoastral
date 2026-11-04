import type { HttpClient } from './http-client';

export interface ChatSource { id: string; obra: string; pagina: string }
export interface ChatMessage { id?: number; role: 'user' | 'assistant'; content: string; fontes: ChatSource[] }

/** Situação do chat do usuário: se o plano inclui, quantas perguntas restam e quando renova.
 * `limite` e `restantes` são null quando não há limite (administrador). */
export interface ChatLimits {
  plano: string;
  habilitado: boolean;
  limite: number | null;
  usadas: number;
  restantes: number | null;
  renova_em: string;
}
export interface ChatHistory extends ChatLimits { mensagens: ChatMessage[] }
/** Por que a resposta foi ou não contada: `segura` (nada passou na conferência), `sem_fonte`, `fora_do_tema`
 * (recusada sem chamar a IA) ou `respondida`. Só `respondida` conta na cota. */
export type ChatMotivo = 'respondida' | 'sem_fonte' | 'segura' | 'fora_do_tema';
export interface ChatAnswer extends ChatLimits { answer: string; fontes: ChatSource[]; contada: boolean; motivo: ChatMotivo }

export const createChatApi = (http: HttpClient) => ({
  async getChatHistory(): Promise<ChatHistory> {
    return await http.request('/api/chat/history', { method: 'GET' });
  },

  async sendChatMessage(message: string): Promise<ChatAnswer> {
    return await http.request('/api/chat/message', { method: 'POST', body: JSON.stringify({ message }) }, 90000);
  },

  async clearChatHistory(): Promise<{ ok: boolean }> {
    return await http.request('/api/chat/history', { method: 'DELETE' });
  },
});
