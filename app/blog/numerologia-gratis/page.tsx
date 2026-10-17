import type { Metadata } from 'next';
import { BlogSidebar } from '@/components/blog-sidebar';
import { MiniMapForm } from '@/components/mini-map-form';
import { SITE } from '@/lib/blog';
import '@/styles/blog.css';

const TITLE = 'Mapa numerológico grátis: Destino, Expressão e Motivação por e-mail';
const DESCRIPTION = 'Informe seu nome e a data de nascimento e receba por e-mail o seu mini mapa numerológico, com textos de obra de referência.';

export const metadata: Metadata = {
  title: TITLE,
  description: DESCRIPTION,
  alternates: { canonical: `${SITE}/blog/numerologia-gratis` },
  openGraph: { title: TITLE, description: DESCRIPTION, url: `${SITE}/blog/numerologia-gratis`, type: 'website', locale: 'pt_BR' },
};

export default function NumerologiaGratisPage() {
  return (
    <div className="blog-page">
      <div className="blog-shell">
        <BlogSidebar />
        <main className="blog">
          <article className="blog-article">
            <header>
              <p className="blog-eyebrow">Grátis</p>
              <h1>Seu mini mapa numerológico por e-mail</h1>
            </header>
            <p className="blog-summary">Receba seu Caminho do Destino, sua Expressão e sua Motivação.</p>
            <MiniMapForm kind="numerology" source="blog-numerologia" />
          </article>
        </main>
      </div>
    </div>
  );
}
