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

  return (
    <div className="blog-share" role="group" aria-label="Compartilhar este artigo">
      <span className="blog-share-label">Compartilhar</span>
      {canNativeShare && (
        <button type="button" className="blog-share-btn blog-share-native" onClick={nativeShare}>Compartilhar no celular</button>
      )}
      {shareLinks(url, title).map((l) => (
        <a key={l.id} className="blog-share-btn" href={l.href} target={l.id === 'email' ? undefined : '_blank'}
          rel="noopener noreferrer" aria-label={`Compartilhar no ${l.label}`}>{l.label}</a>
      ))}
      <button type="button" className="blog-share-btn" onClick={copy} aria-live="polite">{copied ? 'Link copiado!' : 'Copiar link'}</button>
    </div>
  );
}
