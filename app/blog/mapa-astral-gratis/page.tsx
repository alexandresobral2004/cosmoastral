import type { Metadata } from 'next';
import { BlogSidebar } from '@/components/blog-sidebar';
import { MiniMapForm } from '@/components/mini-map-form';
import { SITE } from '@/lib/blog';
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
    <div className="bg-noite-estrelada relative min-h-screen leading-[1.7] text-lua">
      <div className="mx-auto max-w-[1280px] min-[900px]:grid min-[900px]:grid-cols-[250px_minmax(0,1fr)] min-[900px]:items-start">
        <BlogSidebar />
        <main className="mx-auto min-w-0 max-w-[1040px] px-4 pb-16 pt-5 min-[900px]:pl-6">
          <article className="mx-auto max-w-[720px]">
            <header className="mb-2 mt-3 text-center">
              <p className="mb-1.5 mt-0 text-[13px] font-bold uppercase tracking-[.12em] text-laranja">Grátis</p>
              <h1 className="my-2 text-[clamp(28px,5vw,40px)] font-normal leading-[1.15] text-white [font-family:var(--font-serif,Georgia,serif)]">Mapa astral grátis por e-mail</h1>
            </header>
            <p className="my-[22px] border-l-[3px] border-laranja pl-4 text-[20px] italic leading-[1.6] text-dourado-claro [font-family:var(--font-serif,Georgia,serif)]">Descubra seu Sol, sua Lua e, com a hora de nascimento, o seu Ascendente.</p>
            <MiniMapForm kind="astral" source="blog-mapa-astral" />
          </article>
        </main>
      </div>
    </div>
  );
}
