# Estudo de custos e perfis de assinatura (CosmoAstral)

Data: 18/10/2026. Os valores em R$ usam **US$ 1 = R$ 5,50** (premissa minha, não pesquisada; troque no script se o câmbio mudar).

## 1. Como ler os números

| Tipo | Significa |
|---|---|
| **Fonte** | preço público consultado (links no fim) |
| **Medido** | tirado do código ou do ambiente desta máquina |
| **Premissa** | estimativa minha; precisa ser conferida com uso real |

O sistema **não grava quantos tokens cada chamada gasta**. Por isso os custos abaixo são estimativas. O primeiro passo prático é registrar `usage` (tokens de entrada e saída) de cada chamada de IA.

## 2. De onde vem o custo hoje

| Item | Situação | Custo |
|---|---|---|
| IA de texto (interpretações) | OpenAI `gpt-4o-mini` (**medido** no `.env`: `OPENAI_MODEL`) | US$ 0,15 / 1M tokens de entrada e US$ 0,60 / 1M de saída (**fonte**) |
| IA dos artigos do blog | `gpt-4o` (`BLOG_MODEL`), mais `gpt-image-1` para capas | gpt-4o: US$ 2,50 / 1M de entrada e US$ 10 / 1M de saída (**fonte**). Imagem: **não levantado** |
| Jev (verificação de fidelidade) | `TYPESAFE_API_KEY` ativa, usada na numerologia, no horóscopo e no texto do dia | US$ 0,042 / 1M tokens de entrada; saída grátis (**fonte**; produto em acesso antecipado, confirme a fatura) |
| Busca no livro (RAG) | `fastembed` roda dentro do backend | **R$ 0** de API; só memória/CPU |
| Cálculo do mapa | Swiss Ephemeris, local | **R$ 0** |
| Hospedagem | Railway: `backend`, `Postgres`, `cosmoastral` (frontend) | Hobby US$ 5/mês ou Pro US$ 20/mês, mais uso: RAM US$ 10/GB/mês, CPU US$ 20/vCPU/mês, saída de rede US$ 0,10/GB (**fonte**) |
| E-mail (Brevo), domínio, pagamento | não levantado | ver seção 7 |

**Infraestrutura fixa (premissa):** cerca de **US$ 25/mês (R$ 140)**, faixa de US$ 15 a 40. Base: o backend usa ~164 MiB parado e o frontend ~42 MiB (**medido** no Docker local, não na produção). Confira o consumo real no painel de uso do Railway.

## 3. Custo de IA por funcionalidade (uma geração completa)

Entradas e saídas são **premissas** a partir de `max_tokens` do código e do tamanho dos prompts/trechos do RAG (trechos de ~890 caracteres).

| Funcionalidade | `gpt-4o-mini` | `gpt-4o` |
|---|---|---|
| Mapa natal (6 seções) | R$ 0,07 | R$ 1,11 |
| Planetas/regente (10) | R$ 0,08 | R$ 1,40 |
| Nodos lunares | R$ 0,01 | R$ 0,12 |
| Revolução solar | R$ 0,01 | R$ 0,21 |
| Sinastria | R$ 0,01 | R$ 0,21 |
| Numerologia: interpretação | R$ 0,02 | R$ 0,28 |
| Numerologia: história (8 partes, com Jev) | R$ 0,05 | R$ 0,68 |
| Dívidas cármicas (até 4) | R$ 0,02 | R$ 0,28 |
| Grade de nascimento | R$ 0,01 | R$ 0,10 |
| **Tudo gerado uma vez** | **R$ 0,27** | **R$ 4,38** |
| Texto do dia (30 dias) | R$ 0,06 | — |

**Conclusão 1:** com `gpt-4o-mini` a IA custa **menos de R$ 0,30 por usuário** para gerar tudo. Trocar para `gpt-4o` multiplica o custo por ~16. O modelo escolhido pesa mais que o número de assinantes.

**Conclusão 2:** só o Nodos Lunares e a numerologia ficam salvos no banco. O mapa natal, planetas, revolução solar e sinastria **não têm cache no servidor** (achei só `ai_cache.py`, genérico). Cada reabertura pode pagar de novo. Salvar essas respostas (como fizemos com os nodos) é o corte de custo mais barato.

## 4. O chat (perfil mais caro)

Uma mensagem leva: dados do mapa/numerologia do usuário (~3 mil tokens), histórico recente (~2 mil), 4 trechos do RAG (~1 mil) e a pergunta; a resposta tem ~500 tokens (**premissas**).

| Mensagens por mês | `gpt-4o-mini` | `gpt-4o` |
|---|---|---|
| 1 mensagem | R$ 0,009 | R$ 0,125 |
| 100 | R$ 0,90 | R$ 12,54 |
| 300 | R$ 2,71 | R$ 37,61 |
| 600 | R$ 5,43 | R$ 75,22 |

**Recomendação:** `gpt-4o-mini`, cota mensal fixa (300 mensagens), limite de tokens por resposta, histórico cortado nas últimas 6 trocas e resposta presa às fontes (mesma regra do resto do site: trechos do RAG com marcadores `[F#]`, e o Jev conferindo cada resposta; o custo do Jev é desprezível). Sem cota, um usuário que fale 600 mensagens/mês com `gpt-4o` custaria mais que a assinatura.

O limite atual (`LLM_RATE_LIMIT_PER_MINUTE=30`) é por minuto, em memória. Para o chat falta um **contador mensal por usuário no banco**.

## 5. Perfis de assinatura propostos

Hoje existe só `is_premium` (booleano, marcado pelo administrador) e **nenhum meio de pagamento**. Os preços são proposta de mercado, não derivam do custo (que é muito baixo).

| | **Gratuito** | **Essencial** | **Completo** | **Mestre** |
|---|---|---|---|---|
| Preço/mês (proposta) | R$ 0 | R$ 14,90 | R$ 29,90 | R$ 59,90 |
| Blog, guia de astrologia, horóscopo, mini mapa | sim | sim | sim | sim |
| Cálculo do mapa e da numerologia (tabelas) | sim | sim | sim | sim |
| Interpretações por IA | 3 por mês | mapa natal + planetas + nodos + numerologia | tudo do Essencial + revolução solar, sinastria, dívidas cármicas | tudo do Completo |
| Texto do dia / e-mail diário | — | sim | sim | sim |
| Respostas salvas (sem gastar IA ao reabrir) | sim | sim | sim | sim |
| **Chat com o seu mapa** | — | — | — | **300 mensagens/mês** |
| Prioridade/limite de uso | baixo | normal | alto | alto |

## 6. Margem por assinante (`gpt-4o-mini`)

Taxa do meio de pagamento: **premissa de 5%** (não encontrei a tabela atual; confirme). "Pesado" = 3× o uso normal.

| Perfil | Uso | Preço | IA | Taxa | Sobra | Margem |
|---|---|---|---|---|---|---|
| Essencial | normal | R$ 14,90 | R$ 0,20 | R$ 0,75 | R$ 13,96 | 94% |
| Essencial | pesado | R$ 14,90 | R$ 0,60 | R$ 0,75 | R$ 13,56 | 91% |
| Completo | normal | R$ 29,90 | R$ 0,33 | R$ 1,50 | R$ 28,07 | 94% |
| Completo | pesado | R$ 29,90 | R$ 1,00 | R$ 1,50 | R$ 27,40 | 92% |
| Mestre | normal (300 msg) | R$ 59,90 | R$ 3,05 | R$ 3,00 | R$ 53,86 | 90% |
| Mestre | pesado | R$ 59,90 | R$ 9,14 | R$ 3,00 | R$ 47,76 | 80% |

**Ponto de equilíbrio da infraestrutura (R$ 138/mês):** ~10 assinantes só do Essencial, ~5 só do Completo, ~3 só do Mestre. Não inclui impostos, e-mail, domínio nem o seu tempo.

**Com `gpt-4o` no lugar do mini**, o Mestre com 300 mensagens passaria a custar ~R$ 42 de IA por assinante (margem de ~25%). Por isso a recomendação é manter o mini no chat.

## 6.1 IA de reserva (`gpt-5.6-luna`)

Quando o `gpt-4o-mini` dá erro ou devolve texto vazio, o provedor OpenAI tenta `OPENAI_FALLBACK_MODEL` (padrão `gpt-5.6-luna`; vazio desliga). O modelo existe na conta (conferido pela listagem da API) e respondeu em teste real. **Não achei o preço do `gpt-5.6-luna`**, então o custo das chamadas que caírem no reserva não está nas tabelas acima. Como só entra em caso de falha, o impacto deve ser pequeno, mas confira o gasto depois de alguns dias.

## 7. O que ainda falta saber (não inventei)

1. **Consumo real de tokens**: registrar `usage` de cada chamada por 2 a 4 semanas e refazer a tabela da seção 3.
2. **Consumo real do Railway**: ver o painel de uso do mês.
3. **Taxas do meio de pagamento** (cartão recorrente, Pix, Pix Automático) e impostos: a busca não trouxe as tabelas. O Mercado Pago aceita cartão, Pix e boleto em planos recorrentes; a disponibilidade e as taxas da Stripe no Brasil estão contraditórias nas fontes.
4. **Custo do `gpt-image-1`** (capas do blog) e do Brevo (e-mails).
5. **Preço do Jev** em produção (acesso antecipado).
6. **Direitos autorais**: indexar o livro da Woolfolk e usá-lo num serviço pago exige conferir a licença. Mesmo com o repositório privado, vender respostas baseadas nele é uso comercial.

## 8. Ordem de trabalho sugerida

1. Registrar tokens por chamada (tabela `ai_usage`).
2. Salvar no banco as respostas do mapa natal, planetas, revolução solar e sinastria (padrão `user_interpretations`).
3. Trocar `is_premium` por uma coluna de plano (`free`, `essencial`, `completo`, `mestre`), mantendo o `is_premium` até migrar.
4. Contador mensal por usuário e por plano.
5. Pagamento recorrente (decisão: Mercado Pago ou outro).
6. Chat (`/api/chat`, tabela de mensagens, cota, Jev, fontes) só no Mestre.

## Fontes

- [Preços da OpenAI (agregadores)](https://pricepertoken.com/pricing-page/model/openai-gpt-4o-mini) e [Analytics Vidhya](https://www.analyticsvidhya.com/blog/2024/12/openai-api-cost/): agregadores de terceiros; confirmar em openai.com.
- [Railway: planos](https://docs.railway.com/reference/pricing/plans)
- [Jev / TypeSafe: preço](https://www.aipricing.guru/typesafe-pricing/) e [Zuplo](https://zuplo.com/docs/ai-gateway/jev)
- [Mercado Pago: pagamentos recorrentes](https://www.mercadopago.com.br/blog/como-receber-pagamentos-recorrentes)

Cálculo reproduzível: `custos.py` na pasta de rascunho desta sessão (não faz parte do repositório).
