/** Metadados de apresentação das seções do relatório numerológico. */
export const SECTION_META: Record<string, { label: string; banner?: string; position?: string }> = {
  resumo: { label: 'Essencial' },
  personalidade: { label: 'Quem você é' },
  destino: { label: 'Destino' },
  nome: { label: 'Seu nome', banner: 'nome', position: 'center' },
  passado: { label: 'Passado', banner: 'tempo', position: 'left center' },
  presente: { label: 'Presente', banner: 'tempo', position: 'center' },
  futuro: { label: 'Futuro', banner: 'tempo', position: 'right center' },
  foco: { label: 'Foco agora' },
  simbolismo: { label: 'Simbologia' },
  como_ler: { label: 'Como ler' },
};

export const CYCLE_NAMES: Record<string, string> = { C1: 'Formativo', C2: 'Produtivo', C3: 'Colheita' };

export const IMAGE_NUMBERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22];

export const formatDate = (iso: string): string => {
  const [year, month, day] = iso.split('-');
  return `${day}/${month}/${year}`;
};

export const sectionAnchor = (id: string): string => `nr-${id}`;

/** "Roberto Machado (ABRAN)" -> "Machado". */
export const shortAuthor = (author: string): string => {
  const name = author.replace(/\(.*?\)/g, '').trim();
  return name.split(/\s+/).pop() ?? author;
};

export const shortCite = (fonte: { autor: string; paginas: string }): string => `${shortAuthor(fonte.autor)}, ${fonte.paginas}`;
