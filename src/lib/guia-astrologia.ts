/** Guia de astrologia: monta cada página a partir dos JSON de src/content/guia-astrologia (resumos próprios + citação curta + fonte). */
import ascendenteCafe from '@/content/guia-astrologia/ascendente.json';
import ascendenteWoolfolk from '@/content/guia-astrologia/woolfolk-ascendente.json';
import casasCafe from '@/content/guia-astrologia/casas.json';
import casasWoolfolk from '@/content/guia-astrologia/woolfolk-casas.json';
import planetasCasas from '@/content/guia-astrologia/planetas-casas.json';
import elementos from '@/content/guia-astrologia/elementos.json';
import modalidades from '@/content/guia-astrologia/modalidades.json';
import hemisferios from '@/content/guia-astrologia/hemisferios.json';

export const SITE = 'https://www.cosmoastral.com.br';

export interface FonteItem {
  /** Nome curto de quem escreveu: "Cafe Astrology" ou "Joanna Martine Woolfolk". */
  quem: string;
  /** Obra ou página consultada. */
  obra: string;
  /** Local da leitura: "p. 234" (livro) ou o link da página (site). */
  pagina?: string;
  url?: string;
  resumo: string;
  citacao: string;
}

export interface GuiaBloco { titulo: string; itens: FonteItem[] }
export interface GuiaLink { href: string; label: string }
export interface Guia {
  slug: string;
  h1: string;
  titulo: string;
  descricao: string;
  lead: string;
  blocos: GuiaBloco[];
  veja: GuiaLink[];
  /** Quando existir, um nível acima na navegação. */
  grupo: { href: string; label: string };
}

type Cafe = { resumo: string; citacao: string; fonte: { nome: string; pagina: string; url: string } };
type Woolfolk = { resumo: string; citacao: string; pagina: number };

const WOOLFOLK = { quem: 'Joanna Martine Woolfolk', obra: "The Only Astrology Book You'll Ever Need" };

const cafeItem = (c: Cafe): FonteItem => ({
  quem: c.fonte.nome, obra: c.fonte.pagina, url: c.fonte.url, resumo: c.resumo, citacao: c.citacao,
});
const woolfolkItem = (w: Woolfolk): FonteItem => ({ ...WOOLFOLK, pagina: `p. ${w.pagina}`, resumo: w.resumo, citacao: w.citacao });

const ASC = ascendenteCafe.itens as Record<string, Cafe & { signo: string }>;
const ASC_W = ascendenteWoolfolk.itens as Record<string, Woolfolk & { signo: string }>;
const CASAS_C = casasCafe.itens as Record<string, Cafe & { casa: number }>;
const CASAS_W = casasWoolfolk.itens as Record<string, Woolfolk & { casa: number }>;
const PC = planetasCasas.itens as Record<string, Cafe & { planeta: string; casa: number }>;

export const SIGNOS = Object.keys(ASC);
export const PLANETAS = ['sol', 'lua', 'mercurio', 'venus', 'marte', 'jupiter', 'saturno', 'urano', 'netuno', 'plutao'];
export const CONCEITOS: Record<string, { titulo: string; data: typeof elementos | typeof modalidades | typeof hemisferios }> = {
  elementos: { titulo: 'Os 4 elementos do mapa', data: elementos },
  modalidades: { titulo: 'As 3 modalidades do mapa', data: modalidades },
  hemisferios: { titulo: 'Hemisférios e quadrantes do mapa', data: hemisferios },
};

export const AVISO = 'Resumo feito pela equipe do CosmoAstral a partir das obras citadas; as aspas são trechos curtos no idioma original (inglês). Astrologia é uma tradição interpretativa, não ciência: use como reflexão.';

const nomePlaneta = (slug: string) => (PC[`${slug}-casa-1`] ?? { planeta: slug }).planeta;
const nomeSigno = (slug: string) => ASC[slug].signo;

export function listSlugs(): string[] {
  return [
    ...SIGNOS.map((s) => `ascendente-em-${s}`),
    ...Array.from({ length: 12 }, (_, i) => `casa-${i + 1}`),
    ...PLANETAS.flatMap((p) => Array.from({ length: 12 }, (_, i) => `${p}-na-casa-${i + 1}`)),
    ...Object.keys(CONCEITOS),
  ];
}

export function getGuia(slug: string): Guia | null {
  let m = slug.match(/^ascendente-em-([a-z]+)$/);
  if (m && ASC[m[1]]) {
    const s = m[1];
    const nome = nomeSigno(s);
    return {
      slug, h1: `Ascendente em ${nome}: o que significa`,
      titulo: `Ascendente em ${nome}: significado e características`,
      descricao: `O que a astróloga Joanna Martine Woolfolk e o Cafe Astrology dizem de quem tem ${nome} no Ascendente, em linguagem simples e com as fontes.`,
      lead: `O Ascendente é o signo que estava nascendo no horizonte na hora do seu nascimento e costuma ser ligado à primeira impressão que você causa. Veja o que duas fontes dizem sobre ${nome} nessa posição.`,
      blocos: [
        { titulo: 'Segundo Joanna Martine Woolfolk', itens: [woolfolkItem(ASC_W[s])] },
        { titulo: 'Segundo o Cafe Astrology', itens: [cafeItem(ASC[s])] },
      ],
      veja: SIGNOS.filter((x) => x !== s).map((x) => ({ href: `/guia-astrologia/ascendente-em-${x}`, label: nomeSigno(x) })),
      grupo: { href: '/guia-astrologia#ascendente', label: 'Ascendente' },
    };
  }
  m = slug.match(/^casa-(\d+)$/);
  if (m && CASAS_C[`casa-${m[1]}`]) {
    const n = Number(m[1]);
    return {
      slug, h1: `Casa ${n} no mapa astral: o que significa`,
      titulo: `Casa ${n} no mapa astral: significado`,
      descricao: `Que área da vida a casa ${n} representa no mapa astral, segundo Joanna Martine Woolfolk e o Cafe Astrology.`,
      lead: `As 12 casas dividem o mapa em áreas da vida. Aqui está a casa ${n} e, mais abaixo, o que cada planeta significa quando está nela.`,
      blocos: [
        { titulo: 'Segundo Joanna Martine Woolfolk', itens: [woolfolkItem(CASAS_W[`casa-${n}`])] },
        { titulo: 'Segundo o Cafe Astrology', itens: [cafeItem(CASAS_C[`casa-${n}`])] },
      ],
      veja: PLANETAS.map((p) => ({ href: `/guia-astrologia/${p}-na-casa-${n}`, label: `${nomePlaneta(p)} na casa ${n}` })),
      grupo: { href: '/guia-astrologia#casas', label: 'As 12 casas' },
    };
  }
  m = slug.match(/^([a-z]+)-na-casa-(\d+)$/);
  if (m && PC[`${m[1]}-casa-${m[2]}`]) {
    const p = PC[`${m[1]}-casa-${m[2]}`];
    const n = Number(m[2]);
    return {
      slug, h1: `${p.planeta} na casa ${n}: o que significa`,
      titulo: `${p.planeta} na casa ${n}: significado no mapa astral`,
      descricao: `O que significa ter ${p.planeta} na casa ${n} do mapa astral, segundo o Cafe Astrology, em linguagem simples e com a fonte.`,
      lead: `A casa mostra em que área da vida o planeta atua. Veja o que a fonte diz de ${p.planeta} na casa ${n}.`,
      blocos: [{ titulo: 'Segundo o Cafe Astrology', itens: [cafeItem(p)] }],
      veja: [
        { href: `/guia-astrologia/casa-${n}`, label: `O que é a casa ${n}` },
        ...PLANETAS.filter((x) => x !== m![1]).map((x) => ({ href: `/guia-astrologia/${x}-na-casa-${n}`, label: `${nomePlaneta(x)} na casa ${n}` })),
      ],
      grupo: { href: '/guia-astrologia#planetas', label: 'Planetas nas casas' },
    };
  }
  const c = CONCEITOS[slug];
  if (c) {
    const topo = (c.data as { fonte: { nome: string; pagina: string; url: string } }).fonte;
    const itens = c.data.itens as Record<string, { nome: string; resumo: string; citacao: string }>;
    return {
      slug, h1: c.titulo, titulo: c.titulo,
      descricao: `${c.titulo}, explicados em linguagem simples a partir do Cafe Astrology.`,
      lead: 'Conceitos usados para ler a distribuição dos planetas no mapa.',
      blocos: Object.values(itens).map((i) => ({
        titulo: i.nome,
        itens: [{ quem: topo.nome, obra: topo.pagina, url: topo.url, resumo: i.resumo, citacao: i.citacao }],
      })),
      veja: Object.entries(CONCEITOS).filter(([k]) => k !== slug).map(([k, v]) => ({ href: `/guia-astrologia/${k}`, label: v.titulo })),
      grupo: { href: '/guia-astrologia#conceitos', label: 'Conceitos' },
    };
  }
  return null;
}

export const INDICE = {
  ascendente: SIGNOS.map((s) => ({ href: `/guia-astrologia/ascendente-em-${s}`, label: nomeSigno(s) })),
  casas: Array.from({ length: 12 }, (_, i) => ({ href: `/guia-astrologia/casa-${i + 1}`, label: `Casa ${i + 1}` })),
  planetas: PLANETAS.map((p) => ({ nome: nomePlaneta(p), slug: p })),
  conceitos: Object.entries(CONCEITOS).map(([k, v]) => ({ href: `/guia-astrologia/${k}`, label: v.titulo })),
};
