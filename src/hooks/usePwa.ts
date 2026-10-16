'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiService } from '@/services/api';
import { detectPlatform, isMobileDevice, isStandalone, urlBase64ToUint8Array, type Platform } from '@/lib/pwa';

interface InstallEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

const pushSupported = () =>
  typeof window !== 'undefined' && 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;

export function usePwa() {
  const [ready, setReady] = useState(false);
  const [platform, setPlatform] = useState<Platform>('other');
  const [mobile, setMobile] = useState(false);
  const [standalone, setStandalone] = useState(false);
  const [installEvent, setInstallEvent] = useState<InstallEvent | null>(null);
  const [permission, setPermission] = useState<NotificationPermission | 'unsupported'>('unsupported');
  const [subscribed, setSubscribed] = useState(false);

  useEffect(() => {
    setPlatform(detectPlatform());
    setMobile(isMobileDevice());
    setStandalone(isStandalone());
    setPermission(pushSupported() ? Notification.permission : 'unsupported');

    const onPrompt = (e: Event) => {
      e.preventDefault(); // guarda para mostrar o botão «Instalar» no momento certo
      setInstallEvent(e as InstallEvent);
    };
    const onInstalled = () => {
      setInstallEvent(null);
      setStandalone(true);
    };
    window.addEventListener('beforeinstallprompt', onPrompt);
    window.addEventListener('appinstalled', onInstalled);

    // Já tem permissão e inscrição: renova o cadastro no servidor (aparelho trocou de conta ou o servidor perdeu o registro)
    (async () => {
      if (pushSupported() && Notification.permission === 'granted') {
        try {
          const reg = await navigator.serviceWorker.ready;
          const sub = await reg.pushManager.getSubscription();
          if (sub) {
            await apiService.subscribePush(sub.toJSON() as { endpoint: string; keys: { p256dh: string; auth: string } });
            setSubscribed(true);
          }
        } catch {
          /* sem sessão ou sem rede: tenta de novo na próxima abertura */
        }
      }
      setReady(true);
    })();

    return () => {
      window.removeEventListener('beforeinstallprompt', onPrompt);
      window.removeEventListener('appinstalled', onInstalled);
    };
  }, []);

  /** Android/Chrome: abre o diálogo nativo de instalação. Só deve ser chamado por um toque do usuário. */
  const install = useCallback(async (): Promise<boolean> => {
    if (!installEvent) return false;
    await installEvent.prompt();
    const { outcome } = await installEvent.userChoice;
    setInstallEvent(null);
    return outcome === 'accepted';
  }, [installEvent]);

  /** Pede a permissão e cadastra o aparelho. Só deve ser chamado por um toque do usuário (exigência do iOS). */
  const enablePush = useCallback(async (): Promise<'ok' | 'denied' | 'error'> => {
    if (!pushSupported()) return 'error';
    const result = await Notification.requestPermission();
    setPermission(result);
    if (result !== 'granted') return 'denied';
    try {
      const reg = await navigator.serviceWorker.ready;
      const key = await apiService.getPushPublicKey();
      const sub =
        (await reg.pushManager.getSubscription()) ??
        (await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: urlBase64ToUint8Array(key) as BufferSource }));
      await apiService.subscribePush(sub.toJSON() as { endpoint: string; keys: { p256dh: string; auth: string } });
      setSubscribed(true);
      return 'ok';
    } catch {
      return 'error';
    }
  }, []);

  const disablePush = useCallback(async (): Promise<void> => {
    if (!pushSupported()) return;
    const reg = await navigator.serviceWorker.ready;
    const sub = await reg.pushManager.getSubscription();
    if (sub) {
      await apiService.unsubscribePush(sub.endpoint).catch(() => undefined);
      await sub.unsubscribe();
    }
    setSubscribed(false);
  }, []);

  return { ready, platform, mobile, standalone, canInstall: installEvent !== null, permission, subscribed, install, enablePush, disablePush };
}
