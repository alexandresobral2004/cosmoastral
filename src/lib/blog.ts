export interface BlogSection { titulo: string; paragrafos: string[]; lista?: string[] }
export interface BlogCard {
  slug: string; kind: 'CURADORIA' | 'CEU_SEMANA' | 'TEMA'; title: string; description: string; category: string;
  image_url: string | null; image_alt: string | null; published_at: string | null;
}
export interface BlogArticle extends BlogCard {
  summary: string; sections: BlogSection[];
  sources: Array<{ titulo: string; url: string }>;
  origin: { veiculo: string; pais: string; titulo: string; url: string } | null;
}

export const SITE = 'https://www.cosmoastral.com.br';
// Navegador: NEXT_PUBLIC_API_URL ou vazio (mesmo site, o proxy /api do Next leva ao backend).
const PUBLIC_API = process.env.NEXT_PUBLIC_API_URL || '';
// Servidor do Next (páginas renderizadas no container): fala direto com o backend, nunca com localhost.
const API = process.env.BACKEND_URL?.replace(/\/$/, '') || PUBLIC_API || 'http://localhost:8000';

export const imageSrc = (url: string | null): string | null => (url ? `${PUBLIC_API}${url}` : null);
/** Versões menores da capa (480/720/1200 px) para o atributo srcset. */
export const imageSrcSet = (url: string | null): string | undefined =>
  url ? [480, 720, 1200].map((w) => `${PUBLIC_API}${url}?w=${w} ${w}w`).join(', ') : undefined;
/** Endereço absoluto da imagem, para Open Graph e dados estruturados. */
export const absoluteImage = (url: string | null): string | null => (url ? `${PUBLIC_API || SITE}${url}` : null);

export async function getBlogList(): Promise<BlogCard[]> {
  try {
    const res = await fetch(`${API}/api/public/blog?limit=100`, { next: { revalidate: 600 } });
    return res.ok ? ((await res.json()) as { articles: BlogCard[] }).articles : [];
  } catch {
    return [];
  }
}

export async function getBlogArticle(slug: string): Promise<BlogArticle | null> {
  try {
    const res = await fetch(`${API}/api/public/blog/${encodeURIComponent(slug)}`, { next: { revalidate: 600 } });
    return res.ok ? ((await res.json()) as BlogArticle) : null;
  } catch {
    return null;
  }
}

export const fmtDate = (iso: string | null): string =>
  iso ? new Date(iso).toLocaleDateString('pt-BR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'America/Sao_Paulo' }) : '';
