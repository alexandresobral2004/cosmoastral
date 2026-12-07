/** Classes compartilhadas do relatório numerológico. Constantes de Tailwind: os valores vêm do design do relatório. */

export const FONT_SERIF = 'font-[var(--font-serif)]';

/** Raiz de todo o relatório (antes a classe .nr). O gap fica com quem usa, para cada tela ter o seu. */
export const NR_ROOT = 'flex flex-col font-[var(--font-sans)] text-foreground [&_*]:box-border';

/** Seção do relatório (cartão). */
export const SECTION = 'scroll-mt-20 rounded-3xl border border-border bg-card p-[clamp(1.25rem,3vw,2.25rem)] max-[520px]:rounded-[1.25rem] max-[520px]:p-4';
export const SECTION_HEADER = 'mb-5 flex items-baseline gap-4';

export const BLOCK_TITLE = 'm-0 mb-2 flex items-center gap-2 text-[0.9375rem] font-semibold text-foreground';
/** Faixa de destaque com barra à esquerda (lead da seção). */
export const LEAD = 'm-0 mb-6 rounded-r-xl border-l-3 border-solid border-l-accent bg-muted/35 px-5 py-4';

export const EYEBROW = 'm-0 mb-2 text-[0.75rem] font-semibold uppercase tracking-[0.14em] text-accent';
export const TEXT = 'm-0 mb-3 max-w-[68ch] text-base leading-[1.75] text-muted-foreground';

/* Base, tamanho e cor são separados: juntos eles não conflitam (ex.: min-h do tamanho grande). */
const BTN_BASE =
  'cursor-pointer rounded-xl border border-transparent [font:inherit] [font-weight:600] transition-[transform,box-shadow] duration-150 ease-in-out disabled:cursor-progress disabled:opacity-70 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent';
export const BTN_SIZE = 'min-h-11 px-5 py-2.5';
export const BTN_SIZE_LG = 'min-h-[52px] px-7 py-3.5 text-[1.0625rem]';
export const BTN_PRIMARY_COLOR = 'bg-primary text-[hsl(var(--primary-foreground))] shadow-[0_6px_24px_hsl(var(--primary)/0.35)] enabled:hover:-translate-y-px';
export const BTN_OUTLINE_COLOR = 'border-border bg-transparent text-foreground hover:bg-muted/50';
export const BTN_GHOST_COLOR = 'border-white/45 bg-white/8 text-white hover:bg-white/16';

export const BTN_PRIMARY = `${BTN_BASE} ${BTN_SIZE} ${BTN_PRIMARY_COLOR}`;
export const BTN_LG_PRIMARY = `${BTN_BASE} ${BTN_SIZE_LG} ${BTN_PRIMARY_COLOR}`;
export const BTN_GHOST = `${BTN_BASE} ${BTN_SIZE} ${BTN_GHOST_COLOR}`;
export const BTN_OUTLINE = `${BTN_BASE} ${BTN_SIZE} ${BTN_OUTLINE_COLOR}`;

/** Etiqueta pequena ("do sistema"). */
export const TAG = 'inline-block rounded-full border border-border px-2 py-[0.0625rem] text-[0.75rem] font-medium tracking-[0.02em] text-muted-foreground';
/** Bloco recolhível ("Método", "Como se calcula"...). */
export const DETAILS = 'w-full [&>summary]:cursor-pointer [&>summary]:text-sm [&>summary]:font-semibold [&>summary]:text-foreground [&>summary:focus-visible]:outline-2 [&>summary:focus-visible]:outline-offset-2 [&>summary:focus-visible]:outline-accent [&[open]>summary]:mb-3 max-[520px]:[&>summary]:flex max-[520px]:[&>summary]:min-h-11 max-[520px]:[&>summary]:items-center';

export const SECTION_TITLE = `m-0 ${FONT_SERIF} text-[clamp(1.375rem,3vw,1.75rem)] font-bold leading-[1.2] text-balance`;
export const ERROR = 'mt-3 text-[hsl(var(--destructive,var(--accent)))]';
export const CITE = 'mb-0 mt-1 flex items-center gap-1.5 text-[0.8125rem] leading-normal text-muted-foreground';

/** Cartão da interpretação por IA: borda em gradiente (fundo por cima da borda transparente). */
export const AI = 'rounded-3xl border border-transparent p-[clamp(1.25rem,3vw,2.25rem)] [background:linear-gradient(hsl(var(--card)),hsl(var(--card)))_padding-box,linear-gradient(135deg,hsl(var(--primary)),hsl(var(--accent)))_border-box] max-[520px]:rounded-[1.25rem] max-[520px]:p-4';
export const AI_HEAD = 'mb-4 flex items-center gap-4';
export const AI_EYEBROW = 'm-0 mb-0.5 text-[0.75rem] font-semibold uppercase tracking-[0.14em] text-accent';
export const AI_BADGE = 'inline-flex size-12 shrink-0 items-center justify-center rounded-full bg-[linear-gradient(135deg,hsl(var(--primary)),hsl(var(--accent)))] text-[1.25rem] text-white';
export const AI_BODY = 'mb-4 max-w-[68ch]';

/** Faixa "O que esta parte mostra". */
export const PURPOSE = 'm-0 mb-4 max-w-[68ch] rounded-lg border-l-3 border-solid border-l-accent bg-accent/8 px-3.5 py-2.5 text-[0.9375rem] leading-[1.6] text-foreground';

export const NAV_LINK_ACTIVE = 'bg-primary/16 text-foreground shadow-[inset_0_0_0_1px_hsl(var(--primary)/0.5)]';
