'use client';

import { useEffect, useState } from 'react';

interface Props {
  /** Endereço público do artigo (o mesmo do canonical). */
  url: string;
  title: string;
  /** Texto curto que acompanha o link (a descrição do artigo). */
  text?: string;
}

export const shareLinks = (url: string, title: string) => {
  const u = encodeURIComponent(url);
  const t = encodeURIComponent(title);
  return [
    { id: 'whatsapp', label: 'WhatsApp', href: `https://wa.me/?text=${encodeURIComponent(`${title} ${url}`)}` },
    { id: 'facebook', label: 'Facebook', href: `https://www.facebook.com/sharer/sharer.php?u=${u}` },
    { id: 'x', label: 'X', href: `https://twitter.com/intent/tweet?url=${u}&text=${t}` },
    { id: 'telegram', label: 'Telegram', href: `https://t.me/share/url?url=${u}&text=${t}` },
    { id: 'linkedin', label: 'LinkedIn', href: `https://www.linkedin.com/sharing/share-offsite/?url=${u}` },
    { id: 'email', label: 'E-mail', href: `mailto:?subject=${t}&body=${encodeURIComponent(`${title}\n${url}`)}` },
  ];
};

export function ShareButtons({ url, title, text }: Props) {
  const [canNativeShare, setCanNativeShare] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setCanNativeShare(typeof navigator !== 'undefined' && typeof navigator.share === 'function');
  }, []);

  const nativeShare = async () => {
    try {
      await navigator.share({ title, text, url });
    } catch { /* a pessoa fechou a folha de compartilhamento */ }
  };

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      window.prompt('Copie o link:', url);
    }
  };

  // Base sem cor de fundo/texto: a variante nativa define a sua própria, para não haver duas classes de cor no mesmo botão
  const btn = 'inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border px-4 text-[0.9rem] no-underline [font-family:inherit] hover:bg-laranja/[.18] hover:border-laranja focus-visible:bg-laranja/[.18] focus-visible:border-laranja';
  const padrao = `${btn} border-lilas-suave bg-transparent text-lua`;
  const nativo = `${btn} border-laranja bg-laranja font-bold text-roxo-noite hover:bg-[#FF9D2E] focus-visible:bg-[#FF9D2E]`;
  return (
    <div className="my-5 flex flex-wrap items-center justify-center gap-2" role="group" aria-label="Compartilhar este artigo">
      <span className="mr-1 font-bold text-lilas-claro">Compartilhar</span>
      {canNativeShare && (
        <button type="button" className={nativo} onClick={nativeShare}>Compartilhar no celular</button>
      )}
      {shareLinks(url, title).map((l) => (
        <a key={l.id} className={padrao} href={l.href} target={l.id === 'email' ? undefined : '_blank'}
          rel="noopener noreferrer" aria-label={`Compartilhar no ${l.label}`}>{l.label}</a>
      ))}
      <button type="button" className={padrao} onClick={copy} aria-live="polite">{copied ? 'Link copiado!' : 'Copiar link'}</button>
    </div>
  );
}
