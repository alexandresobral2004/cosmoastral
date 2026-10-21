import type { Metadata } from 'next';
import { BlogHighlight } from '@/components/blog-highlight';
import { LandingPageClient } from './landing-client';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

export const metadata: Metadata = {
  title: 'Astrologia Online Grátis - Mapa Astral Completo | CosmoAstral',
  description: 'Calcule grátis seu mapa astral completo e receba interpretações personalizadas de astrologia e numerologia, com o céu do dia e horóscopo.',
  keywords: 'astrologia online, mapa astral grátis, astrologia, numerologia, mapa natal, horóscopo personalizado, calcular mapa astral, astrologia brasileira',
  openGraph: {
    images: DEFAULT_OG_IMAGES,
    title: 'Astrologia Online Grátis - Mapa Astral Completo | CosmoAstral',
    description: 'Descubra os segredos das estrelas e transforme sua vida. Acesso 100% gratuito ao seu mapa astral completo com interpretações personalizadas.',
    url: 'https://www.cosmoastral.com.br/',
  },
  alternates: {
    canonical: 'https://www.cosmoastral.com.br/',
  },
};

export default function HomePage() {
  return <LandingPageClient blogSlot={<BlogHighlight />} />;
}
