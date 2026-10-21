import { MetadataRoute } from 'next'

/**
 * Sitemap dinâmico gerado pelo Next.js
 * Este arquivo gera automaticamente o sitemap.xml
 * e garante Content-Type correto
 * 
 * URL: https://www.cosmoastral.com.br/sitemap.xml
 */
import { MOON_SIGNS } from '@/content/lua'
import { getBlogList } from '@/lib/blog'
import { listSlugs } from '@/lib/guia-astrologia'
import { PERIODOS, SIGNOS, type Periodo } from '@/lib/horoscope'

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const articles = await getBlogList()
  const baseUrl = 'https://www.cosmoastral.com.br'
  const currentDate = new Date()
  const published = articles.map((a) => a.published_at).filter(Boolean).map((d) => new Date(d as string).getTime())
  const latestArticle = published.length ? new Date(Math.max(...published)) : undefined

  return [
    {
      url: `${baseUrl}/`,
      lastModified: currentDate,
      changeFrequency: 'daily',
      priority: 1.0,
    },
    {
      url: `${baseUrl}/ceu-de-hoje`,
      lastModified: currentDate,
      changeFrequency: 'daily',
      priority: 0.9,
    },
    {
      url: `${baseUrl}/numerologia/numero-do-dia`,
      lastModified: currentDate,
      changeFrequency: 'daily',
      priority: 0.8,
    },
    {
      url: `${baseUrl}/lua/fases`,
      changeFrequency: 'weekly',
      priority: 0.7,
    },
    // Páginas de conteúdo fixo vão sem lastModified: data inventada faz o Google ignorar o campo no site todo
    ...MOON_SIGNS.map((s) => ({
      url: `${baseUrl}/lua/lua-em-${s.slug}`,
      changeFrequency: 'weekly' as const,
      priority: 0.6,
    })),
    { url: `${baseUrl}/blog`, lastModified: latestArticle ?? currentDate, changeFrequency: 'weekly', priority: 0.7 },
    { url: `${baseUrl}/blog/mapa-astral-gratis`, changeFrequency: 'monthly', priority: 0.9 },
    { url: `${baseUrl}/blog/numerologia-gratis`, changeFrequency: 'monthly', priority: 0.8 },
    ...(Object.keys(PERIODOS) as Periodo[]).flatMap((p) => [
      { url: `${baseUrl}/blog/horoscopo/${p}`, lastModified: currentDate, changeFrequency: 'daily' as const, priority: 0.8 },
      ...SIGNOS.map((s) => ({ url: `${baseUrl}/blog/horoscopo/${p}/${s.slug}`, lastModified: currentDate,
        changeFrequency: 'daily' as const, priority: 0.7 })),
    ]),
    ...articles.map((a) => ({
      url: `${baseUrl}/blog/${a.slug}`,
      lastModified: a.published_at ? new Date(a.published_at) : currentDate,
      changeFrequency: 'monthly' as const,
      priority: 0.6,
    })),
    { url: `${baseUrl}/guia-astrologia`, changeFrequency: 'monthly', priority: 0.7 },
    ...listSlugs().map((slug) => ({
      url: `${baseUrl}/guia-astrologia/${slug}`,
      changeFrequency: 'monthly' as const,
      priority: 0.5,
    })),
  ]
}
