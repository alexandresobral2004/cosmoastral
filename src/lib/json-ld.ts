/**
 * JSON-LD para dentro de <script type="application/ld+json">.
 * JSON.stringify não escapa "<": um título com "</script>" fecharia o bloco e o resto rodaria como código.
 * Trocar "<" por < mantém o JSON válido e o mesmo texto, sem a sequência que fecha o script.
 */
export function jsonLdHtml(dados: unknown): string {
  return JSON.stringify(dados).replace(/</g, '\\u003c');
}
