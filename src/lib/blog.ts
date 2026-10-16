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
const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const imageSrc = (url: string | null): string | null => (url ? `${API}${url}` : null);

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
