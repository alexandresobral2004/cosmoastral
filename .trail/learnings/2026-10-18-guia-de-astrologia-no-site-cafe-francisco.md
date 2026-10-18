---
title: "Guia de astrologia no site: Cafe Astrology + Woolfolk, citações conferidas, busca em inglês no RAG"
author: Francisco
date: 2026-10-18
branch: main
cost: { minutes: 69, tokens: 693645 }
touches:
  - app/sitemap.ts
  - backend/rag_index_fastembed/documents.json
  - backend/rag_index_fastembed/embeddings.npy
  - backend/rag_index_fastembed/metadata.json
  - src/components/blog-sidebar.tsx
  - "__tests__/lib/guia-astrologia.test.ts"
  - "__tests__/pages/guia-astrologia-page.test.tsx"
  - "app/guia-astrologia/[slug]/page.tsx"
  - app/guia-astrologia/page.tsx
  - src/content/guia-astrologia/ascendente.json
---

## Decided
Páginas estáticas em /guia-astrologia (147: ascendente nos 12 signos, 12 casas, 10 planetas × 12 casas, elementos/modalidades/hemisférios), dados em src/content/guia-astrologia/*.json, montadas por src/lib/guia-astrologia.ts. Cada item = resumo próprio em português + citação curta (≤20 palavras, em inglês) + fonte (site com link, livro com página IMPRESSA). Sem IA em tempo de execução.
Citações do Cafe Astrology conferidas LITERALMENTE contra o HTML bruto (curl comum funciona nesse site; 159/159 depois de corrigir "These natives…"). Citações da Woolfolk conferidas contra o texto da página do PDF (24/24), normalizando ligaduras e espaços.
O livro da Woolfolk (docs/livros, PDF em inglês) foi acrescentado ao índice do RAG com backend/scripts/add_book_to_index.py (incremental). Página impressa = página do PDF − 15. A busca (rag_service_fastembed._search_recovering_index) agora junta uma busca em inglês (app/services/query_translation.py) com cota de vagas, senão os guias em português sempre vencem e o livro nunca aparece.

## Tried and ruled out
Astro.com e Astro-Seek como fonte: bloqueiam leitura automática (403 / "Checking your browser"); não contornado. A ferramenta WebFetch devolve resumo de um modelo menor, não o texto bruto: nunca tratar as aspas dela como literais sem conferir.
rebuild_rag_index.py: apagaria a numerologia, porque os PDFs de numerologia não estão no projeto (backend/numerologia não existe). Embeddings de 2000 trechos de uma vez estouram a memória do container (saída 137): usar lotes de 50 com batch_size=8.
Stellium: nenhuma fonte (nem no glossário do Cafe Astrology); ficou de fora.

## Watch out
Repo é PÚBLICO e backend/rag_index_fastembed/documents.json contém o texto dos livros. O índice com a Woolfolk está só local (não commitado): só commitar/push depois que o repositório ficar privado. Não usar `git add -A`.
O container do backend guarda o índice em memória: reiniciar para ver as páginas corrigidas.
