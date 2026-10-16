import type { HttpClient } from './http-client';

export interface PushSubscriptionJson {
  endpoint: string;
  keys: { p256dh: string; auth: string };
}

export const createPushApi = (http: HttpClient) => ({
  async getPushPublicKey(): Promise<string> {
    const res = await http.request<{ key: string }>('/api/push/public-key', { method: 'GET' });
    return res.key;
  },

  async subscribePush(subscription: PushSubscriptionJson): Promise<void> {
    await http.request('/api/push/subscribe', { method: 'POST', body: JSON.stringify(subscription) });
  },

  async unsubscribePush(endpoint: string): Promise<void> {
    await http.request('/api/push/unsubscribe', { method: 'POST', body: JSON.stringify({ endpoint }) });
  },
});
