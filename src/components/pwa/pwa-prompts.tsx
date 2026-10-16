'use client';

import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { usePwa } from '@/hooks/usePwa';
import { dismiss, isDismissed, isIosSafari } from '@/lib/pwa';
import { useLanguage } from '@/i18n';
import '@/styles/pwa.css';

const INSTALL_KEY = 'install';
const PUSH_KEY = 'push';
const REAPPEAR_DAYS = 14;
const SHOW_AFTER_MS = 3500;

const ShareIcon = () => (
  <svg className="pwa-inline-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M12 3v12M8 7l4-4 4 4M6 11H5a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-8a1 1 0 0 0-1-1h-1" />
  </svg>
);

/**
 * Convites do app, só em celular e depois que a pessoa já entrou:
 * 1) instalar na tela inicial (Android abre o diálogo nativo; iPhone recebe o passo a passo, pois o Safari não tem diálogo);
 * 2) ativar os avisos do dia (o navegador só mostra o pedido de permissão depois de um toque, e no iPhone só com o app instalado).
 */
export function PwaPrompts() {
  const { language } = useLanguage();
  const pt = language === 'pt';
  const pwa = usePwa();
  const [visible, setVisible] = useState(false);
  const [busy, setBusy] = useState(false);
  const [installDone, setInstallDone] = useState(false);

  useEffect(() => {
    const id = setTimeout(() => setVisible(true), SHOW_AFTER_MS);
    return () => clearTimeout(id);
  }, []);

  if (!pwa.ready || !pwa.mobile || !visible) return null;

  const wantsInstall = !pwa.standalone && !installDone && !isDismissed(INSTALL_KEY, REAPPEAR_DAYS);
  const pushPossible = pwa.permission === 'default' && !pwa.subscribed && (pwa.standalone || pwa.platform !== 'ios');
  const wantsPush = !wantsInstall && pushPossible && !isDismissed(PUSH_KEY, REAPPEAR_DAYS);

  const close = (key: string) => {
    dismiss(key);
    setInstallDone(true); // só força a releitura do estado
  };

  if (wantsInstall) {
    const ios = pwa.platform === 'ios';
    return (
      <aside className="pwa-sheet" role="dialog" aria-labelledby="pwa-install-title">
        <img className="pwa-icon" src="/icons/icon-192.png" alt="" width={48} height={48} />
        <div className="pwa-text">
          <h2 id="pwa-install-title">{pt ? 'Instale o CosmoAstral' : 'Install CosmoAstral'}</h2>
          {ios ? (
            isIosSafari() ? (
              <ol className="pwa-steps">
                <li>{pt ? 'Toque em' : 'Tap'} <ShareIcon /> <strong>{pt ? 'Compartilhar' : 'Share'}</strong> {pt ? 'na barra do Safari' : 'in Safari'}</li>
                <li>{pt ? 'Escolha' : 'Choose'} <strong>{pt ? 'Adicionar à Tela de Início' : 'Add to Home Screen'}</strong></li>
              </ol>
            ) : (
              <p>{pt ? 'No iPhone, abra este endereço no Safari para instalar o app.' : 'On iPhone, open this page in Safari to install the app.'}</p>
            )
          ) : pwa.canInstall ? (
            <p>{pt ? 'Abre em tela cheia, como um app, direto da sua tela inicial.' : 'Opens full screen, like an app, from your home screen.'}</p>
          ) : (
            <p>{pt ? 'Abra o menu ⋮ do navegador e toque em «Instalar app».' : 'Open the browser ⋮ menu and tap “Install app”.'}</p>
          )}
        </div>
        <div className="pwa-actions">
          {pwa.canInstall && (
            <button
              type="button"
              className="pwa-btn pwa-btn-primary"
              disabled={busy}
              onClick={async () => {
                setBusy(true);
                const accepted = await pwa.install();
                setBusy(false);
                if (accepted) setInstallDone(true);
                else close(INSTALL_KEY);
              }}
            >
              {pt ? 'Instalar' : 'Install'}
            </button>
          )}
          <button type="button" className="pwa-btn" onClick={() => close(INSTALL_KEY)}>
            {ios || !pwa.canInstall ? (pt ? 'Entendi' : 'Got it') : pt ? 'Agora não' : 'Not now'}
          </button>
        </div>
      </aside>
    );
  }

  if (wantsPush) {
    return (
      <aside className="pwa-sheet" role="dialog" aria-labelledby="pwa-push-title">
        <div className="pwa-icon pwa-icon-bell" aria-hidden="true">🔔</div>
        <div className="pwa-text">
          <h2 id="pwa-push-title">{pt ? 'Receba a orientação do dia' : 'Get your daily guidance'}</h2>
          <p>{pt ? 'Um aviso curto toda manhã com o clima do seu dia. Você pode desligar quando quiser.' : 'A short notice every morning. You can turn it off anytime.'}</p>
        </div>
        <div className="pwa-actions">
          <button
            type="button"
            className="pwa-btn pwa-btn-primary"
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              const result = await pwa.enablePush();
              setBusy(false);
              if (result === 'ok') {
                toast.success(pt ? 'Avisos ativados' : 'Notifications on', {
                  description: pt ? 'Você receberá a orientação do dia de manhã.' : 'You will get the daily guidance each morning.',
                });
              } else if (result === 'denied') {
                dismiss(PUSH_KEY);
              } else {
                toast.error(pt ? 'Não foi possível ativar os avisos agora' : 'Could not turn on notifications');
              }
            }}
          >
            {pt ? 'Ativar avisos' : 'Turn on'}
          </button>
          <button type="button" className="pwa-btn" onClick={() => close(PUSH_KEY)}>{pt ? 'Agora não' : 'Not now'}</button>
        </div>
      </aside>
    );
  }

  return null;
}
