# Plano: landing focada no sistema (sem artigos do blog)

> Status: proposta para aprovação. Nada foi alterado no código.
> Origem: feedback de 03/11/2026 sobre a landing: artigos com imagens grandes e letras pequenas, e a decisão de que a landing fala do sistema, não do blog.

## 1. Diagnóstico

**Na landing atual** (`src/components/landing-page.tsx`), o bloco do blog entra logo abaixo do hero, pelo `blogSlot` (linha 94). Ele usa `src/components/blog-highlight.tsx`, com capas de 360px de largura e texto de metadados pequeno (`bh-meta`). Problemas:
- **Imagens grandes:** as capas dominam a primeira dobra no celular e empurram o conteúdo do sistema para baixo.
- **Letras pequenas:** metadados e resumos ficam pequenos demais para ler, com pouco contraste sobre o fundo escuro.
- **Foco errado:** a landing deveria vender o sistema. O blog tem página própria (`/blog`) e serve ao SEO, não à conversão.

**Outros pontos a conferir** na mesma landing:
- A seção `landing-testimonials` (linha 265) provavelmente mostra depoimentos. A decisão de 03/11 foi **não ter depoimentos por enquanto**, porque não há autorização de clientes. Se o conteúdo for fictício, ele precisa sair.
- As seções `landing-social-proof`, `landing-benefits` e `landing-features` precisam ser revisadas com a mesma régua: falam do sistema, com linguagem simples, sem números que não sejam verdadeiros.

## 2. Objetivo

A landing apresenta **o que o sistema faz para a pessoa** e leva ao cadastro gratuito. O blog fica fora dela, com um link discreto no rodapé para `/blog`.

## 3. Estrutura proposta (ordem da página)

1. **Hero** (mantém o conceito da seção 4 do plano de planos):
   - Título: "O que o seu mapa diz sobre o seu momento?"
   - Subtítulo: uma frase sobre o que o sistema entrega (mapa astral e numerologia, com orientação, sem previsões fechadas).
   - CTA principal: "Calcular meu mapa grátis". CTA secundário: "Ver os planos".

2. **Como funciona (3 passos):**
   1. Informe a data, a hora e o local de nascimento.
   2. Receba a leitura do seu mapa e do seu nome.
   3. Aprofunde com o texto do dia, os ciclos e as relações, quando quiser.

3. **O que você encontra no sistema** (um card por recurso, com ícone, nome e uma frase de resultado):
   - **Mapa astral:** o significado dos seus planetas e casas, em linguagem simples.
   - **Numerologia:** número de vida, expressão e outros números do seu nome e da sua data.
   - **Texto do dia:** a energia do dia para o seu signo e o seu número, por e-mail (plano Essencial).
   - **Ciclos e relações:** revolução solar e sinastria (plano Completo).
   - **Chat com o seu mapa:** perguntas livres com respostas baseadas no seu mapa (plano Mestre).
   - **Guia de astrologia:** explicações dos signos, casas e planetas, para aprender com calma.

4. **Demonstração do mapa gratuito:** uma visualização simplificada do mapa astral e do mapa numerológico, como pede o plano gratuito (decisão de 03/11). É a prova de valor antes do cadastro.

5. **Planos:** tabela comparativa com o Gratuito como primeiro card, cotas explícitas e a ressalva dos primeiros 7 dias (ver `docs/PLANO-PLANOS-E-LANDING-GUIA.md`, seção 8).

6. **Cancelamento e reembolso:** resumo de uma linha, com link para o texto completo (seção 8.1 do mesmo documento).

7. **FAQ** (5 a 7 perguntas): hora exata de nascimento, cancelamento, privacidade dos dados, diferença entre o gratuito e os pagos.

8. **Aviso de conteúdo:** "Conteúdo de autoconhecimento e entretenimento. Não substitui orientação médica, financeira ou jurídica."

9. **Rodapé:** links para o guia de astrologia, o blog (`/blog`), política de privacidade e termos.

**Removido da landing:** o bloco de artigos do blog (`blogSlot`) e a seção de depoimentos enquanto não houver autorização.

## 4. Legibilidade e imagens (requisitos)

Esta é a parte que resolve o problema visual, e vale para toda a landing, não só para o blog:

- **Texto corpo:** mínimo de 16px no celular e 17px no desktop, com altura de linha de 1,5.
- **Títulos de seção:** 28px no celular, 40px no desktop. Subtítulos: 18px.
- **Contraste:** texto claro sobre fundo escuro com contraste mínimo de 4,5:1 (WCAG AA). Metadados e legendas com pelo menos 14px e cor com contraste suficiente.
- **Imagens:** largura máxima de 100% da coluna, proporção fixa (16:9 ou 4:3) e `sizes` correto. Nenhuma imagem decorativa ocupa mais que uma dobra do celular.
- **Cards:** no celular, uma coluna; no desktop, até três colunas. Padding interno de 20px.
- **Teste:** conferir em 360px (celular pequeno), 390px (iPhone) e 1280px (desktop), sem rolagem horizontal.

## 5. Mudanças técnicas (para a implementação)

1. Remover o `blogSlot` de `app/page.tsx` e de `landing-client.tsx`, ou deixar o parâmetro sem uso (preferível remover para não deixar código morto).
2. Criar a seção "O que você encontra no sistema" como componente próprio, com dados em um arquivo de conteúdo (`src/content/landing-sistema.ts`), igual aos outros conteúdos do projeto.
3. Ajustar os estilos da landing com as medidas da seção 4, em tokens (variáveis CSS) em vez de valores soltos.
4. Remover ou esconder a seção `landing-testimonials` até haver autorização.
5. Manter `/blog` e o `BlogHighlight` onde já aparecem fora da landing (não apagar o componente se outra página usar).
6. Ajustar os testes da landing que dependem do bloco do blog.

## 6. Critérios de aceite

- A landing não mostra nenhum artigo do blog.
- Em 360px, a primeira dobra mostra o título, o subtítulo e o CTA principal, sem imagem grande antes do texto.
- Nenhum texto do corpo abaixo de 16px no celular.
- A landing não tem depoimentos enquanto a seção de autorização estiver pendente.
- Os CTAs levam a `/login` (cadastro) e à seção de planos.
- Testes da landing passam, e o `npx tsc --noEmit` continua sem erros.

## 7. Cronograma

- **Dia 1:** aprovar este plano e o conteúdo dos cards (seção 3, item 3).
- **Dia 2:** remover o blog da landing e criar a seção do sistema, com o conteúdo.
- **Dia 3:** aplicar a legibilidade (seção 4) e testar em 360px, 390px e 1280px.
- **Dia 4:** remover depoimentos, ajustar testes e revisar com o checklist de produção (`docs/CHECKLIST_PRODUCAO_LANDING.md`).

## 8. Decisões (aprovadas em 04/11/2026)

1. **Blog:** sai da landing e continua só em `/blog`, com link no rodapé.
2. **Depoimentos:** removidos de vez da landing. Só voltam quando houver autorização de clientes.
3. **Demonstração do mapa gratuito:** com dados fictícios, sem nome real.
4. **Ordem:** a demonstração do mapa gratuito vem logo depois de "Como funciona", antes da seção "O que você encontra no sistema". O visitante vê o produto antes de ler a lista de recursos. Ordem final:
   1. Hero
   2. Como funciona (3 passos)
   3. Demonstração do mapa gratuito (mapa astral e numerológico, fictícios)
   4. O que você encontra no sistema
   5. Planos
   6. Cancelamento e reembolso (resumo)
   7. FAQ
   8. Aviso de conteúdo
   9. Rodapé

## 9. Riscos

- **Remover o blog da landing reduz a entrada orgânica** se o blog for a principal porta de entrada hoje. Medir antes e depois no Search Console.
- **Demonstração com dados reais** pode expor informações de alguém. Usar sempre dados fictícios.
- **Texto grande demais** no celular cansa e gera abandono. Testar com pessoas reais, se possível.
