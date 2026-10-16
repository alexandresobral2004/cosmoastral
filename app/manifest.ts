import type { MetadataRoute } from 'next';

export default function manifest(): MetadataRoute.Manifest {
  return {
    id: '/dashboard',
    name: 'CosmoAstral',
    short_name: 'CosmoAstral',
    description: 'Seu mapa astral, a orientação do dia e a numerologia na palma da mão.',
    lang: 'pt-BR',
    start_url: '/dashboard?source=pwa',
    scope: '/',
    display: 'standalone',
    orientation: 'portrait',
    background_color: '#160f24',
    theme_color: '#1a1a2e',
    categories: ['lifestyle', 'entertainment'],
    icons: [
      { src: '/icons/icon-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
      { src: '/icons/icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any' },
      { src: '/icons/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
    ],
    shortcuts: [
      { name: 'Orientação do dia', url: '/dashboard?source=shortcut', icons: [{ src: '/icons/icon-192.png', sizes: '192x192' }] },
      { name: 'Céu de hoje', url: '/ceu-de-hoje', icons: [{ src: '/icons/icon-192.png', sizes: '192x192' }] },
    ],
  };
}
