import React from 'react';
import { render, screen, act, fireEvent, waitFor } from '@testing-library/react';
import { detectPlatform, dismiss, isDismissed, isIosSafari, urlBase64ToUint8Array } from '@/lib/pwa';
import { MobileBottomNav } from '@/components/mobile-bottom-nav';

const subscribePush = jest.fn().mockResolvedValue(undefined);
const getPushPublicKey = jest.fn().mockResolvedValue('BPk_-AAA');
jest.mock('@/services/api', () => ({
  apiService: {
    subscribePush: (...a: unknown[]) => subscribePush(...a),
    getPushPublicKey: () => getPushPublicKey(),
    unsubscribePush: jest.fn(),
  },
}));
jest.mock('@/i18n', () => ({ useLanguage: () => ({ language: 'pt' }) }));
jest.mock('sonner', () => ({ toast: { success: jest.fn(), error: jest.fn() } }));

import { PwaPrompts } from '@/components/pwa/pwa-prompts';

const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile/15E148 Safari/604.1';
const IPHONE_CHROME = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 CriOS/120.0 Mobile/15E148 Safari/604.1';
const ANDROID = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36';
const DESKTOP = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0 Safari/537.36';

function setEnv({ ua, standalone = false, push = false, permission = 'default' as NotificationPermission }: { ua: string; standalone?: boolean; push?: boolean; permission?: NotificationPermission }) {
  Object.defineProperty(window.navigator, 'userAgent', { value: ua, configurable: true });
  Object.defineProperty(window.navigator, 'platform', { value: ua.includes('Macintosh') ? 'MacIntel' : 'x', configurable: true });
  Object.defineProperty(window.navigator, 'maxTouchPoints', { value: ua.includes('Macintosh') ? 0 : 5, configurable: true });
  window.matchMedia = ((q: string) => ({ matches: q.includes('standalone') ? standalone : false, media: q, addEventListener() {}, removeEventListener() {},
    addListener() {}, removeListener() {}, onchange: null, dispatchEvent: () => false })) as typeof window.matchMedia;
  const w = window as unknown as Record<string, unknown>;
  const n = window.navigator as unknown as Record<string, unknown>;
  if (push) {
    w.PushManager = function PushManager() {};
    w.Notification = Object.assign(jest.fn(), { permission, requestPermission: jest.fn().mockResolvedValue('granted') });
    Object.defineProperty(n, 'serviceWorker', {
      configurable: true,
      value: { ready: Promise.resolve({ pushManager: {
        getSubscription: jest.fn().mockResolvedValue(null),
        subscribe: jest.fn().mockResolvedValue({ toJSON: () => ({ endpoint: 'https://push.example/abc', keys: { p256dh: 'p', auth: 'a' } }), endpoint: 'https://push.example/abc' }),
      } }) },
    });
  } else {
    delete w.PushManager;
    delete w.Notification;
    Object.defineProperty(n, 'serviceWorker', { configurable: true, value: undefined });
    delete n.serviceWorker;
  }
}

async function renderPrompts() {
  jest.useFakeTimers();
  const view = render(<PwaPrompts />);
  await act(async () => { await Promise.resolve(); });
  await act(async () => { jest.advanceTimersByTime(4000); });
  jest.useRealTimers();
  return view;
}

beforeEach(() => { localStorage.clear(); jest.clearAllMocks(); });

describe('utilitários do PWA', () => {
  it('detecta iPhone, Android e computador, e o Safari do iPhone', () => {
    setEnv({ ua: IPHONE }); expect(detectPlatform()).toBe('ios'); expect(isIosSafari()).toBe(true);
    setEnv({ ua: IPHONE_CHROME }); expect(isIosSafari()).toBe(false);
    setEnv({ ua: ANDROID }); expect(detectPlatform()).toBe('android');
    setEnv({ ua: DESKTOP }); expect(detectPlatform()).toBe('other');
  });
  it('lembra que o convite foi dispensado por 14 dias', () => {
    expect(isDismissed('x', 14)).toBe(false);
    dismiss('x');
    expect(isDismissed('x', 14)).toBe(true);
    localStorage.setItem('pwa-dismiss:x', String(Date.now() - 15 * 86_400_000));
    expect(isDismissed('x', 14)).toBe(false);
  });
  it('converte a chave VAPID base64url para bytes', () => {
    const bytes = urlBase64ToUint8Array('AQID_w');
    expect(Array.from(bytes)).toEqual([1, 2, 3, 255]);
  });
});

describe('MobileBottomNav', () => {
  it('marca a aba ativa, troca de seção e o último botão abre o menu', () => {
    const onSelect = jest.fn(); const onMore = jest.fn();
    const Icon = () => <svg />;
    render(<MobileBottomNav items={[{ id: 'a', label: 'Início', icon: Icon as never }, { id: 'b', label: 'Mapa', icon: Icon as never }]}
      activeId="b" onSelect={onSelect} onMore={onMore} moreLabel="Menu" />);
    expect(screen.getByRole('button', { name: 'Mapa' })).toHaveAttribute('aria-current', 'page');
    fireEvent.click(screen.getByRole('button', { name: 'Início' }));
    expect(onSelect).toHaveBeenCalledWith('a');
    fireEvent.click(screen.getByRole('button', { name: 'Menu' }));
    expect(onMore).toHaveBeenCalled();
  });
});

describe('PwaPrompts', () => {
  it('no computador não mostra nada', async () => {
    setEnv({ ua: DESKTOP });
    await renderPrompts();
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('iPhone no Safari: mostra o passo a passo de Compartilhar e Adicionar à Tela de Início', async () => {
    setEnv({ ua: IPHONE });
    await renderPrompts();
    expect(screen.getByRole('dialog')).toHaveTextContent('Instale o CosmoAstral');
    expect(screen.getByText('Compartilhar')).toBeInTheDocument();
    expect(screen.getByText('Adicionar à Tela de Início')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Instalar' })).toBeNull(); // o Safari não tem diálogo de instalação
  });

  it('iPhone em outro navegador pede para abrir no Safari', async () => {
    setEnv({ ua: IPHONE_CHROME });
    await renderPrompts();
    expect(screen.getByRole('dialog')).toHaveTextContent('Safari');
  });

  it('Android: guarda o evento do navegador e o botão Instalar abre o diálogo nativo só no toque', async () => {
    setEnv({ ua: ANDROID });
    await renderPrompts();
    const prompt = jest.fn().mockResolvedValue(undefined);
    const event = Object.assign(new Event('beforeinstallprompt', { cancelable: true }), { prompt, userChoice: Promise.resolve({ outcome: 'accepted' }) });
    act(() => { window.dispatchEvent(event); });
    expect(event.defaultPrevented).toBe(true);
    expect(prompt).not.toHaveBeenCalled();
    fireEvent.click(await screen.findByRole('button', { name: 'Instalar' }));
    await waitFor(() => expect(prompt).toHaveBeenCalledTimes(1));
  });

  it('«Agora não» dispensa o convite e ele não volta na próxima abertura', async () => {
    setEnv({ ua: IPHONE });
    const first = await renderPrompts();
    fireEvent.click(screen.getByRole('button', { name: 'Entendi' }));
    expect(isDismissed('install', 14)).toBe(true);
    first.unmount();
    setEnv({ ua: IPHONE });
    await renderPrompts();
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('app instalado com permissão pendente: oferece os avisos e cadastra o aparelho só depois do toque', async () => {
    setEnv({ ua: ANDROID, standalone: true, push: true });
    await renderPrompts();
    expect(screen.getByRole('dialog')).toHaveTextContent('Receba a orientação do dia');
    expect((window as unknown as { Notification: { requestPermission: jest.Mock } }).Notification.requestPermission).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Ativar avisos' }));
    await waitFor(() => expect(subscribePush).toHaveBeenCalledWith({ endpoint: 'https://push.example/abc', keys: { p256dh: 'p', auth: 'a' } }));
    expect(getPushPublicKey).toHaveBeenCalled();
  });

  it('permissão já negada: não insiste', async () => {
    setEnv({ ua: ANDROID, standalone: true, push: true, permission: 'denied' });
    await renderPrompts();
    expect(screen.queryByRole('dialog')).toBeNull();
  });
});
