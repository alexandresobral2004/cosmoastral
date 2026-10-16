/** Utilidades do app instalável (PWA): plataforma, modo standalone, dispensa de convites e chave do push. */

export type Platform = 'ios' | 'android' | 'other';

export const detectPlatform = (): Platform => {
  if (typeof navigator === 'undefined') return 'other';
  const ua = navigator.userAgent;
  // iPadOS 13+ se apresenta como Mac com tela de toque
  if (/iphone|ipad|ipod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) return 'ios';
  if (/android/i.test(ua)) return 'android';
  return 'other';
};

/** Celular ou tablet: sistema móvel, ou tela de toque estreita. Computador comum fica de fora. */
export const isMobileDevice = (): boolean => {
  if (typeof window === 'undefined') return false;
  return detectPlatform() !== 'other' || (window.matchMedia('(pointer: coarse)').matches && window.innerWidth <= 820);
};

/** Já aberto pelo ícone da tela inicial (sem barra do navegador). */
export const isStandalone = (): boolean => {
  if (typeof window === 'undefined') return false;
  return window.matchMedia('(display-mode: standalone)').matches || (navigator as Navigator & { standalone?: boolean }).standalone === true;
};

/** No iPhone, só o Safari instala (Chrome e Firefox do iOS não têm «Adicionar à Tela de Início» completo). */
export const isIosSafari = (): boolean => detectPlatform() === 'ios' && !/CriOS|FxiOS|EdgiOS|OPiOS/i.test(navigator.userAgent);

const DAY_MS = 86_400_000;

export const isDismissed = (key: string, days: number): boolean => {
  try {
    const at = Number(localStorage.getItem(`pwa-dismiss:${key}`));
    return Boolean(at) && Date.now() - at < days * DAY_MS;
  } catch {
    return false;
  }
};

export const dismiss = (key: string): void => {
  try {
    localStorage.setItem(`pwa-dismiss:${key}`, String(Date.now()));
  } catch {
    /* sem armazenamento: o convite pode reaparecer, sem prejuízo */
  }
};

/** Chave pública VAPID (base64url) no formato que o PushManager exige. */
export const urlBase64ToUint8Array = (base64: string): Uint8Array => {
  const padded = (base64 + '='.repeat((4 - (base64.length % 4)) % 4)).replace(/-/g, '+').replace(/_/g, '/');
  const raw = atob(padded);
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
};
