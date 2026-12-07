import { jsonLdHtml } from '@/lib/json-ld';

describe('jsonLdHtml', () => {
  it('não deixa um título fechar o <script> da página', () => {
    const html = jsonLdHtml({ headline: '</script><script>alert(1)</script>' });
    expect(html).not.toContain('<');
    expect(html).not.toContain('</script>');
  });

  it('continua sendo JSON válido e devolve o mesmo texto', () => {
    const dados = { headline: 'Lua "cheia" & Sol <3' };
    expect(JSON.parse(jsonLdHtml(dados))).toEqual(dados);
  });
});
