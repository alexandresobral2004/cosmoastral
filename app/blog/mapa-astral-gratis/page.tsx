import type { Metadata } from 'next';
import { BlogSidebar } from '@/components/blog-sidebar';
import { MiniMapForm } from '@/components/mini-map-form';
import { SITE } from '@/lib/blog';
import '@/styles/blog.css';
import { DEFAULT_OG_IMAGES } from '@/lib/seo';

const TITLE = 'Mapa astral grátis: Sol, Lua e Ascendente por e-mail';
const DESCRIPTION = 'Informe data, hora e cidade de nascimento e receba por e-mail o seu mini mapa astral, calculado com efemérides reais.';

export const metadata: Metadata = {
  title: TITLE,
  description: DESCRIPTION,
  alternates: { canonical: `${SITE}/blog/mapa-astral-gratis` },
  openGraph: { images: DEFAULT_OG_IMAGES, title: TITLE, description: DESCRIPTION, url: `${SITE}/blog/mapa-astral-gratis`, type: 'website', locale: 'pt_BR' },
};

export default function MapaAstralGratisPage() {
  return (
    <div className="blog-page">
      <div className="blog-shell">
        <BlogSidebar />
        <main className="blog">
          <article className="blog-article">
            <header>
              <p className="blog-eyebrow">Grátis</p>
              <h1>Mapa astral grátis por e-mail</h1>
            </header>
            <p className="blog-summary">Descubra seu Sol, sua Lua e, com a hora de nascimento, o seu Ascendente.</p>
            <MiniMapForm kind="astral" source="blog-mapa-astral" />
          </article>
        </main>
      </div>
    </div>
  );
}
