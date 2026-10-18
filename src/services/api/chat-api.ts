import type { HttpClient } from './http-client';

export interface ChatSource { id: string; obra: string; pagina: string }
export interface ChatMessage { id?: number; role: 'user' | 'assistant'; content: string; fontes: ChatSource[] }

/** Situação do chat do usuário: se o plano inclui, quantas perguntas restam e quando renova. */
export interface ChatLimits {
  plano: string;
  habilitado: boolean;
  limite: number;
  usadas: number;
  restantes: number;
  renova_em: string;
}
export interface ChatHistory extends ChatLimits { mensagens: ChatMessage[] }
export interface ChatAnswer extends ChatLimits { answer: string; fontes: ChatSource[]; contada: boolean }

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
