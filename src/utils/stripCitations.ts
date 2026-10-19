/** Tira citações de livro do tipo "(Machado, pp. 39-40)" de textos já salvos; o usuário não vê obras nem páginas. */
const CITATION = /\s*\((?:[^()]*\bpp?\.[^()]*)\)/g;

export const stripCitations = (text: string): string => text.replace(CITATION, '').replace(/ {2,}/g, ' ').replace(/ ([.,;:])/g, '$1');
