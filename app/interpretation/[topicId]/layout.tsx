import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Interpretação Astrológica Detalhada | CosmoAstral',
  description: 'Descubra interpretações detalhadas dos planetas em seu mapa astral. Análise completa de signos, casas e aspectos planetários.',
  keywords: 'interpretação astrológica, planetas em signos, casas astrológicas, aspectos planetários, análise mapa natal',
  openGraph: {
    title: 'Interpretação Astrológica Detalhada | CosmoAstral',
    description: 'Descubra interpretações detalhadas dos planetas em seu mapa astral.',
    url: 'https://www.cosmoastral.com.br/interpretation',
  },
  // Área logada: a interpretação depende do mapa de quem entrou
  robots: { index: false, follow: false },
};

export default function InterpretationLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
