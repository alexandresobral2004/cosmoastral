import { PwaRegister } from '@/components/pwa/pwa-register';
import type { Metadata } from 'next';
import { ThemeProvider } from '@/components/theme-provider';
import { LanguageProvider } from '@/i18n';
import { Toaster } from '@/components/ui/sonner';
import { ScrollToTop } from '@/components/scroll-to-top';
import Script from 'next/script';
import '@/index.css';
import '@/styles/tailwind.css';

export const metadata: Metadata = {
  title: {
    default: 'Astrologia Online Grátis - Mapa Astral Completo e Interpretações | CosmoAstral',
    template: '%s | CosmoAstral',
  },
  description: 'Calcule grátis seu mapa astral completo, com interpretações de planetas, signos e casas, revolução solar, sinastria, numerologia e o céu de cada dia.',
  keywords: [
    'astrologia',
    'astrologia online',
    'astrologia grátis',
    'astrologia brasileira',
    'mapa astral',
    'mapa astral grátis',
    'mapa astral completo',
    'mapa natal',
    'calcular mapa astral',
    'calcular mapa natal',
    'horóscopo',
    'horóscopo personalizado',
    'horóscopo diário',
    'interpretação astrológica',
    'interpretação mapa natal',
    'signos',
    'signos do zodíaco',
    'meu signo',
    'qual meu signo',
    'planetas',
    'planetas em signos',
    'casas astrológicas',
    'trânsitos planetários',
    'trânsitos astrológicos',
    'revolução solar',
    'retorno solar',
    'sinastria',
    'compatibilidade astrológica',
    'numerologia',
    'mapa numerológico',
    'ascendente',
    'meio do céu',
    'regente do mapa',
    'aspectos planetários',
    'astrologia karmica',
    'astrologia védica',
    'astrologia ocidental',
  ],
  authors: [{ name: 'CosmoAstral' }],
  creator: 'CosmoAstral',
  publisher: 'CosmoAstral',
  robots: {
    index: true,
    follow: true,
  },
  openGraph: {
    type: 'website',
    locale: 'pt_BR',
    url: 'https://www.cosmoastral.com.br/',
    siteName: 'CosmoAstral',
    title: 'Astrologia Online Grátis - Mapa Astral Completo | CosmoAstral',
    description: 'Plataforma completa de astrologia online gratuita. Calcule seu mapa astral grátis, descubra interpretações detalhadas de planetas, signos e casas. Revolução Solar, Sinastria, Numerologia. Conselhos diários baseados em trânsitos planetários.',
    // A imagem vem de app/opengraph-image.tsx (vale para todas as páginas sem imagem própria)
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Astrologia Online Grátis - Mapa Astral Completo',
    description: 'Plataforma completa de astrologia online. Calcule seu mapa astral, receba interpretações detalhadas e conselhos diários baseados em trânsitos planetários.',
  },
  // Sem canonical aqui: cada página define o seu; herdar o da home faria o Google descartar a página
  icons: {
    icon: [
      { url: '/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
      { url: '/icons/icon-512.png', sizes: '512x512', type: 'image/png' },
    ],
    apple: '/icons/apple-touch-icon.png',
  },
  metadataBase: new URL('https://www.cosmoastral.com.br'),
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <head>
        {/* Umami no HTML do servidor (não via next/script), para aparecer no <head> de quem lê a página. Só com as duas variáveis definidas. */}
        {process.env.NEXT_PUBLIC_UMAMI_SRC && process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID && (
          <script
            defer
            src={process.env.NEXT_PUBLIC_UMAMI_SRC}
            data-website-id={process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID}
            data-domains="cosmoastral.com.br,www.cosmoastral.com.br"
          />
        )}
        <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
        <meta name="theme-color" content="#1a1a2e" />
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
        <meta name="apple-mobile-web-app-title" content="CosmoAstral" />
        <meta name="mobile-web-app-capable" content="yes" />
        
        {/* Schema.org Structured Data */}
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              '@context': 'https://schema.org',
              '@graph': [
                {
                  '@type': 'Organization',
                  '@id': 'https://www.cosmoastral.com.br/#organization',
                  name: 'CosmoAstral',
                  url: 'https://www.cosmoastral.com.br',
                  logo: 'https://www.cosmoastral.com.br/icons/icon-512.png',
                },
                {
                  '@type': 'WebSite',
                  '@id': 'https://www.cosmoastral.com.br/#website',
                  name: 'CosmoAstral',
                  url: 'https://www.cosmoastral.com.br',
                  inLanguage: 'pt-BR',
                  publisher: { '@id': 'https://www.cosmoastral.com.br/#organization' },
                },
                {
              '@type': 'WebApplication',
              name: 'CosmoAstral - Astrologia Online',
              alternateName: 'CosmoAstral',
              description: 'Plataforma completa de astrologia online gratuita. Calcule seu mapa astral completo, descubra interpretações detalhadas de planetas, signos e casas astrológicas. Receba conselhos diários baseados em trânsitos planetários.',
              url: 'https://www.cosmoastral.com.br',
              applicationCategory: 'LifestyleApplication',
              operatingSystem: 'Web',
              offers: {
                '@type': 'Offer',
                price: '0',
                priceCurrency: 'BRL',
              },
              featureList: [
                'Mapa astral personalizado e completo',
                'Cálculo preciso de mapa natal',
                'Interpretações detalhadas de planetas em signos e casas',
                'Análise de aspectos planetários',
                'Conselhos diários baseados em trânsitos',
                'Visualização interativa do mapa natal',
                'Análise de ascendente, sol e lua',
                'Interpretação de casas astrológicas',
                'Revolução Solar',
                'Sinastria e compatibilidade',
                'Numerologia',
                'Trânsitos futuros',
              ],
                },
              ],
            }),
          }}
        />
      </head>
      <body>
        <ThemeProvider>
          <LanguageProvider>
            {children}
            <Toaster richColors position="top-center" />
            <ScrollToTop />
            <PwaRegister />
          </LanguageProvider>
        </ThemeProvider>
        {/* O script do Google Sign-In (~99 KiB) é carregado só na tela de login (auth-portal.tsx). */}
        {/* Google Analytics (opcional) - Configure NEXT_PUBLIC_GA_ID no .env.local */}
        {process.env.NEXT_PUBLIC_GA_ID && (
          <>
            <Script
              src={`https://www.googletagmanager.com/gtag/js?id=${process.env.NEXT_PUBLIC_GA_ID}`}
              strategy="afterInteractive"
            />
            <Script id="google-analytics" strategy="afterInteractive">
              {`
                window.dataLayer = window.dataLayer || [];
                function gtag(){dataLayer.push(arguments);}
                gtag('js', new Date());
                gtag('config', '${process.env.NEXT_PUBLIC_GA_ID}');
              `}
            </Script>
          </>
        )}
      </body>
    </html>
  );
}
