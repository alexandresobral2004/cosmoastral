type UmamiData = Record<string, string | number | boolean>;

declare global {
  interface Window {
    umami?: { track: (name: string, data?: UmamiData) => void };
  }
}

/** Registra um evento no Umami. Nunca lança: analytics não pode quebrar a tela nem o formulário. */
export function track(name: string, data?: UmamiData): void {
  try {
    window.umami?.track(name, data);
  } catch {
    // Script bloqueado ou com erro: o evento se perde, a página segue.
  }
}
