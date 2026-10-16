# Plano: Orientação Diária (Astrologia + Numerologia)

Status: proposta para decisão · 2026-10-16

## 0. Andamento (2026-10-16)

| Fase | Situação |
|---|---|
| 1 · Base numerológica | feita (`numerology_cycles.py`, 9 testes) |
| 2 · Motor de pontuação | feita (`daily_scoring.py`, 13 testes) |
| 3 · Leitura diária | feita no backend: texto com IA validada e modelo de reserva, cache por dia (`daily_guidance`), endpoints `/api/daily-guidance`, `/week` e `/feedback` |
| 4 · Tela | cartão «Orientação do dia» e visão «Sua semana» (7 dias, melhores dias, atenção) no dashboard, mobile first. **Falta** o calendário mensal e o detalhe por tema |
| 5 · Engajamento | **opcional e desligado por padrão**: o usuário liga e desliga o resumo da manhã numa chave no dashboard; descadastro em um clique no e-mail (com `List-Unsubscribe`). Envio: `POST /api/daily-guidance/email/run` com o cabeçalho `X-Cron-Secret`, chamado uma vez por dia (ex.: 7h de Brasília) por um agendador do Railway. Para funcionar em produção: definir `CRON_SECRET` no backend, criar o agendador e ter o domínio verificado no Resend com `EMAIL_FROM` no domínio verificado |
| 6 · Calibração | pendente (a avaliação «foi útil?» já é gravada) |
| SEO S0 | feita; **não publicar antes** de o `www` apontar para o Railway e a raiz redirecionar |
| SEO S1 | feita em parte: página pública `/ceu-de-hoje` (HTML no servidor, um H1, tabela de posições, aspectos, FAQ, JSON-LD de FAQ e breadcrumb, canonical, no sitemap) alimentada por `GET /api/public/sky-today`. `/numerologia/numero-do-dia` com calculadora de dia pessoal também feita. páginas de Lua (fases e 12 signos, com datas reais em horário de Brasília) também feitas |

Limites conhecidos da primeira versão:
- Os trânsitos lentos (Júpiter a Plutão) vêm do calculador existente; Sol, Lua, Mercúrio, Vênus e Marte entram por `fast_transits.py`, com orbe de 3° a 4° (até 6 aspectos por dia).
- Mercúrio retrógrado é calculado (longitude geocêntrica); o aviso fixo do painel antigo foi ligado a esse dado.
- O orbe é estimado pela posição do dia dentro da janela do trânsito.
- O Jev confere o texto da IA (fiel, inventa, fatalista) além do vocabulário fechado. Reprova pela soma das probabilidades ruins, porque a «confiança» dele mede concentração numa opção só. Sem chave ou com falha, o texto segue só com a barreira de vocabulário.
- A tabela número↔planeta e os pesos 60/40 usam os valores padrão do plano e esperam sua revisão.
- Corrigido no caminho: o calculador de trânsitos perdia os trânsitos de Saturno e Netuno ao Ascendente (nome `None` no dicionário).

### Decisões do §10 assumidas (2026-10-16), revisáveis

| Decisão | Valor adotado | Onde mudar |
|---|---|---|
| Tabela número↔planeta | padrão do plano: 4 e 8 em Saturno, 7 em Netuno, 9 em Marte | `BRIDGE_PLANET` em `daily_scoring.py` |
| Virada do ano pessoal | 1º de janeiro | `numerology_cycles.py` |
| Pesos | 60% céu, 40% números; mês 0,3 e ano 0,2 sobre o dia | `ASTRO_WEIGHT`, `NUMERO_WEIGHT`, `MONTH_FACTOR`, `YEAR_FACTOR` |
| Números mestres | mostrar o mestre e o reduzido; encadear pelo reduzido | `numerology_cycles.py` |
| E-mail da manhã | opcional, desligado por padrão | tabela `daily_email_pref` |
| Plano pago | **tudo gratuito por enquanto**: ainda não há cobrança no produto. Proposta quando houver: gratuito = leitura do dia e páginas públicas; pago = calendário de 60 dias, e-mail da manhã, mapa de outra pessoa e histórico | a definir com a decisão de preços |

Calendário mensal (60 dias), aspectos da Lua e dos planetas rápidos ao mapa natal e as páginas de Lua (`/lua/fases` e `/lua/lua-em-<signo>`, 12 signos) estão feitos.

## 1. Objetivo

Dar a cada usuário, todo dia, uma leitura curta e acionável que cruze o **céu do dia sobre o mapa dele** (trânsitos) com os **ciclos numerológicos pessoais** (ano, mês e dia pessoal). O cálculo é feito em código determinístico; a IA só redige o texto, sempre presa aos dados calculados.

Resultado esperado para o usuário, em 5 segundos:
- **Clima do dia** (3 linhas) e **Ação do dia** (1 a 3 bullets).
- **O que favorecer / o que adiar**, por tema: Amor, Trabalho, Dinheiro, Emoção, Comunicação.
- **Selo de convergência** quando astrologia e numerologia apontam para o mesmo tema.

## 2. O que já existe no código (aproveitar)

| Peça | Onde | Observação |
|---|---|---|
| Efemérides (Swiss Ephemeris) | `swiss_ephemeris_calculator.py` | motor de posições |
| Fase da Lua e info do dia | `daily_info_calculator.py` | `get_daily_info` |
| Lua fora de curso | `moon_void_calculator.py` | VOC já calculado |
| Trânsitos sobre o mapa natal | `transits_calculator.py` (aspectos, orbe 8°, início/fim) e `api/interpretation/transits.py` (`/transits/current`) | base do vetor de trânsitos |
| Descrição de trânsitos | `transit_descriptions.py` | textos-base |
| Melhores momentos | `best_timing_calculator.py` | reaproveitar em "melhores dias" |
| Numerologia | `numerology_calculator.py`: caminho de vida, expressão, ciclos, desafios e `calculate_personal_year` | **faltam mês e dia pessoal** |
| IA presa a fontes + guardrail | `numerology_ai.py`, `jev_service.py` (`is_faithful`) | mesmo padrão para o texto diário |
| Cache de LLM | `ai_cache.py`, tabela `llm_cache` | evita regerar |
| Tela atual | `src/components/daily-advice-section.tsx` | hoje usa textos fixos por casa da Lua |
| E-mail | `email_service.py` (Resend) | canal para o resumo da manhã |

Lacuna principal: hoje a leitura diária é estática (por casa da Lua) e não conversa com a numerologia nem com os trânsitos pessoais.

## 3. Pesquisa: como a numerologia ajuda no dia a dia

### 3.1 Os três relógios pessoais (método pitagórico)

- **Ano Pessoal** = redução de (dia de nascimento + mês de nascimento + ano corrente). Já implementado.
- **Mês Pessoal** = Ano Pessoal + mês do calendário, reduzido.
- **Dia Pessoal** = Mês Pessoal + dia do calendário, reduzido.

Ponto técnico: a redução teosófica (raiz digital) é aditiva, então as variantes encontradas nas fontes (somar partes reduzidas ou todos os dígitos de uma vez) dão o **mesmo número de 1 a 9**. A única divergência real está nos **mestres 11, 22 e 33**: guardar o valor bruto e o reduzido (11 é lido como "2 com intensidade de 11").
Outra divergência entre escolas: o ano pessoal virar em **1º de janeiro** (maioria) ou no **aniversário**. Padrão sugerido: 1º de janeiro, com opção nas configurações.

### 3.2 O tom de cada número (síntese própria, em linguagem de cuidado)

| Nº | Tema do dia | Favorece | Pede cautela |
|---|---|---|---|
| 1 | iniciativa | começar, decidir, tomar a frente | impaciência, impor-se |
| 2 | cooperação | ouvir, parcerias, diplomacia, descanso afetivo | indecisão, hipersensibilidade |
| 3 | expressão | comunicar, criar, socializar | dispersão, gastos por impulso |
| 4 | estrutura | organizar, rotina, prazos, finanças práticas | rigidez, sobrecarga |
| 5 | movimento | mudanças, viagens, negociações, aprender | inconstância, excessos |
| 6 | cuidado | família, casa, compromissos, estética | excesso de responsabilidade |
| 7 | recolhimento | estudo, análise, silêncio, espiritualidade | isolamento, decidir sem dados |
| 8 | realização | negócios, metas, autoridade, dinheiro | controle, workaholismo |
| 9 | encerramento | concluir, perdoar, doar, limpar pendências | recomeçar cedo demais |
| 11 | intuição elevada | inspiração, mentoria | ansiedade, nervosismo |
| 22 | construção | projetos grandes, visão prática | pressão de perfeição |
| 33 | serviço | cuidar de outros | esquecer de si |

Regra do projeto (aprendizado de 2026-10-15): **nenhum texto copiado de livros ou sites**. Métodos e ideias entram; as frases são nossas.

### 3.3 Camadas de tempo (o que torna a numerologia útil de verdade)

- **Ano Pessoal** dá a *estação* (1 semear … 9 colher e encerrar).
- **Mês Pessoal** dá o *capítulo* do mês.
- **Dia Pessoal** dá o *tom* do dia.
- **Número do Dia universal** (soma da data do calendário) é o clima coletivo; serve de pano de fundo.
- Também entram os ciclos longos que já temos (picos/realizações e desafios) como contexto fixo.

### 3.4 Limites honestos da evidência

As fontes consultadas são, na maioria, sites de calculadoras e entretenimento; nenhuma traz evidência de que esses números **prevejam** eventos. Também divergem na fórmula do dia pessoal (a soma "mês pessoal + dia" é a mais comum). O produto deve se apresentar como **ferramenta de reflexão e planejamento**, com linguagem de tendência e sem fatalismo. Isso também reduz risco jurídico e de reclamações.

Fontes consultadas: [método de dia/mês/ano pessoal](https://www.helenthomas.org/how-to-discover-your-personal-day-in-numerology), [calendário do dia pessoal](https://lbas.lboro.ac.uk/calendar/personal-day-calendar.html), [ano pessoal (Personare)](https://www.personare.com.br/como-calcular-ano-pessoal-m6523), [ano pessoal 2026 (Band)](https://www.band.com.br/horoscopo/colunistas/astrodica/como-calcular-meu-ano-pessoal-para-2026-veja-o-passo-a-passo-202601021550), [correspondência número-planeta](https://astromedha.in/numerology).

## 4. Ponte entre as duas linguagens

### 4.1 Tabela número ↔ planeta (configurável)

As escolas divergem, então a tabela fica em dados editáveis (JSON), não no código:

| Nº | Planeta-ponte (padrão) | Alternativas |
|---|---|---|
| 1 | Sol | |
| 2 | Lua | |
| 3 | Júpiter | |
| 4 | Saturno | Urano / Rahu (tradição védica) |
| 5 | Mercúrio | |
| 6 | Vênus | |
| 7 | Netuno | Ketu / Lua |
| 8 | Saturno | |
| 9 | Marte | |

Decisão editorial pendente (ver §10): 4 e 8 dividem Saturno no padrão; a alternativa é Urano para o 4.

### 4.2 Regras de cruzamento (o "entendimento dos trânsitos")

1. **Convergência**: o planeta-ponte do dia pessoal está ativo no céu (trânsito exato ao natal, Lua em signo dele ou planeta em domicílio). Exemplo: dia pessoal 5 + Mercúrio em trígono com o Sol natal → *dia forte para comunicar e negociar*. Recebe selo e peso extra.
2. **Tensão**: o número pede uma coisa e o céu outra. Exemplo: dia pessoal 1 (iniciar) + Lua fora de curso → *prepare, mas não assine*. A saída é a regra de cautela do céu prevalecer sobre o convite do número.
3. **Complemento**: sem relação direta, o número dá o *tom* e o céu dá o *obstáculo ou facilitador*.
4. **Camadas lentas ↔ ciclos longos**: trânsitos de Júpiter e Saturno (e retornos) lidos junto do Ano Pessoal; planetas rápidos e Lua junto do Mês/Dia Pessoal.
5. **Prioridade de segurança**: Lua fora de curso e Mercúrio retrógrado sempre aparecem como alerta, mesmo se o número for favorável.

## 5. Motor de pontuação (determinístico)

Para cada usuário e dia gerar um vetor por tema `T = {amor, trabalho, dinheiro, emoção, comunicação, energia}` com valores de -1 a +1.

**Astrologia (a):**
- Cada trânsito ativo ao mapa natal: `peso_aspecto × peso_planeta × queda_de_orbe`.
  - Aspectos: trígono/sextil positivos; quadratura/oposição negativos (tensão, que também pode ser "esforço produtivo"); conjunção depende do planeta.
  - Orbe: queda linear (1 no exato, 0 no limite); luminares e planetas rápidos com orbe maior, lentos menores.
- Casa natal tocada pelo trânsito define o **tema** (2, 6, 10 = ação material; 4, 8, 12 = subjetividade; 5 e 7 = amor etc.).
- Dignidade do planeta que transita (domicílio/exaltação ↑, exílio/queda ↓).
- Lua: signo, casa natal, fase, fora de curso (flag de cautela).
- Mercúrio retrógrado (flag).

**Numerologia (n):**
- Dia Pessoal escolhe o vetor-base do número (tabela §3.2 convertida em pesos).
- Mês e Ano Pessoal entram como multiplicadores suaves (0,3 e 0,2) do mesmo vetor.

**Combinação:** `T = 0,6·a + 0,4·n` (pesos em configuração). Convergência soma bônus; tensão registra o conflito em `notas`.

Saída estruturada (é isso que vai ao LLM e ao cache):

```json
{
  "date": "2026-10-16",
  "personal": {"year": 4, "month": 5, "day": 3, "universal_day": 8},
  "sky": {"moon_sign": "Leão", "moon_house": 10, "phase": "Minguante",
          "void_of_course": {"active": false}, "mercury_retrograde": false},
  "transits": [{"planet": "Marte", "aspect": "quadratura", "natal": "Vênus",
                "house": 2, "orb": 1.8, "theme": "dinheiro"}],
  "themes": {"amor": -0.4, "trabalho": 0.5, "dinheiro": -0.6,
             "emocao": 0.1, "comunicacao": 0.7, "energia": 0.3},
  "convergences": [{"theme": "comunicacao", "why": "dia pessoal 3 + Mercúrio em trígono ao Sol"}],
  "tensions": [],
  "focus": "Redução de risco financeiro"
}
```

## 6. Camada de linguagem (IA presa aos dados)

- Prompt de sistema fixo: conselheiro de autocuidado, **zero fatalismo**, tensão traduzida em "energia/impaciência", sem jargão pesado, formato em dois blocos (Clima do Dia, Ação do Dia).
- O LLM recebe **só o JSON do §5**, nunca o mapa cru; proibido citar planeta ou número que não esteja no JSON.
- Validação pós-geração: checagem de termos fora da lista permitida e guardrail do Jev (`jev_service.is_faithful`) já usado na numerologia; reprovou → fallback para texto-modelo em código.
- Cache por `(user_id, date, hash(JSON))` em tabela nova; hash igual não regera. Um dia custa uma chamada por usuário ativo.
- Fallback sem IA: frases-modelo por tema/faixa de pontuação, para o recurso nunca ficar vazio.
- Lembrete do aprendizado anterior: mudar títulos ou textos dos blocos altera as fontes do prompt e o hash; versionar o template.

## 7. Arquitetura e entregas

**Backend**
- `services/numerology_cycles.py`: `personal_month`, `personal_day`, `universal_day`, guardando valor bruto e reduzido (mestres).
- `services/bridge_table.json` + `services/daily_scoring.py`: tabelas e motor de pontuação (§4 e §5).
- `services/daily_guidance_service.py`: orquestra efemérides, VOC, trânsitos, numerologia → JSON.
- `GET /interpretation/daily-guidance?date=` (usuário autenticado, usa o mapa salvo) e `GET /interpretation/daily-guidance/week` (7 dias, só scores).
- Tabela `daily_guidance (user_id, date, payload_json, text, template_version, created_at)`.
- Job diário (cron do Railway) que pré-calcula a leitura dos usuários ativos de madrugada no fuso deles.

**Frontend**
- Reformular `DailyAdviceSection`: topo com Clima + Ação, chips de temas coloridos, selo de convergência, alerta de VOC/Mercúrio.
- Card "Seu dia pessoal" com número, tema e dica em uma linha.
- Visão semanal e calendário mensal ("melhores dias" por tema, usando `best_timing_calculator`).
- Toque no planeta/número abre a explicação curta (desmistificação interativa).

**Engajamento**
- E-mail matinal opcional via Resend (opt-in, link de descadastro); push web numa fase posterior.
- Diário rápido de 1 toque ("como foi o dia?"), que alimenta calibração e retenção.

## 8. Fases

| Fase | Entrega | Critério de pronto |
|---|---|---|
| 1 · Base numerológica | mês, dia e dia universal + testes com casos conhecidos e mestres | testes passando; endpoint `/numerology/cycles/today` |
| 2 · Motor de pontuação | vetor de temas astro + numero, tabela-ponte em JSON | testes de orbe, aspecto, dignidade, VOC; saída JSON estável |
| 3 · Leitura diária | endpoint, tabela, cache, LLM + guardrail + fallback | 30 mapas de teste sem alucinação e sem fatalismo |
| 4 · Tela | nova seção do dashboard, semana e calendário | fluxo de 5 segundos validado em celular |
| 5 · Engajamento | e-mail da manhã, preferências, diário do dia | opt-in e descadastro funcionando |
| 6 · Calibração | métricas e ajuste de pesos | veja §9 |

## 9. Qualidade e métricas

- **Testes**: datas âncora (cálculo conferido à mão), casos de mestre, limites de orbe (89,9° vs 90,1°), virada de mês/ano, fuso horário.
- **Revisão editorial**: tabelas de texto e pesos revisados por você (astrólogo) antes de ir ao ar.
- **Segurança de conteúdo**: sem previsão de morte/doença/acidente; sem aconselhamento financeiro ou médico; aviso de que é orientação de reflexão.
- **Produto**: abertura diária, tempo na tela, taxa de "foi útil" (polegar), retenção D7/D30, opt-in de e-mail.
- **Custo**: tokens por leitura × usuários ativos; meta de poucos centavos por usuário/mês com cache.

## 10. Decisões que preciso de você

1. **Tabela número-planeta**: manter Saturno para 4 e 8, ou usar Urano para o 4?
2. **Virada do ano pessoal**: 1º de janeiro (recomendado) ou aniversário?
3. **Pesos iniciais** astro 60% / numerologia 40% (ajustável): confirma?
4. **Mestres 11/22/33** no dia pessoal: mostrar o mestre e o reduzido juntos (recomendado)?
5. **Canais**: começar só no app, ou já com e-mail matinal na Fase 5?
6. Planos pagos: leitura diária completa para todos ou parte premium (semana, calendário, e-mail)?

## 11. Riscos

- Fontes de numerologia são fracas e divergentes → documentar a escolha de cada regra e deixar editável.
- Texto de IA com tom fatalista ou promessa → prompt rígido + guardrail + fallback.
- Custo de LLM crescer com os usuários → cache por hash e pré-geração.
- Fuso horário e data local errados → calcular sempre no fuso do usuário, testar a virada do dia.
- Percepção de "mesmo texto todo dia" → variar pela combinação de gatilhos e revisar o catálogo de frases.

## 12. Benchmark: Astrolink (análise do que é público)

Método: páginas públicas do site, descrição na App Store e matéria do Canaltech. Não entrei em área logada, não criei conta e não copiei texto ou código. O horóscopo personalizado fica atrás de login, então **como o texto dele é montado é inferência, não observação**.

**O que observei**
- **Céu do Momento (público):** posições de Sol a Plutão, Quíron e Nodo Norte, com signo, grau, indicador de retrogradação, fase da Lua e a lista de «aspectos ativos» com orbe em graus (sextil, trígono, quadratura, oposição). Os orbes observados vão até ~8° (o maior foi 7,86° num trígono). Não vi Lua fora de curso nem dignidades.
- **Horóscopo por signo (público):** só descrição do signo e funil de cadastro. A leitura diária de verdade é a personalizada.
- **Horóscopo personalizado (pago):** três modos, segundo a página deles: **diário** (trânsitos ativos sobre o mapa), **futuro** (trânsitos que se aproximam, para planejar viagem ou reunião) e de **mapa extra** (outra pessoa). A descrição fala em influências «favoráveis ou passíveis de atenção», ou seja, a leitura é um alerta por trânsito, não uma nota única do dia.
- **Outras ferramentas:** biorritmo, ciclo lunar com dicas de humor e dias para decidir, tarot com diário, sinastria, Mapa do Amor.
- **Numerologia:** não aparece no site nem na App Store. É um espaço livre para nós.
- **Produto e preço:** Premium mensal R$ 19,90, trimestral R$ 51,90, semestral R$ 71,90, anual R$ 119,00; Mapa do Amor avulso R$ 49,90. Reclamação de usuário sobre dificuldade de cancelar (evitar isso).
- **Técnica visível:** páginas renderizadas no servidor, JavaScript em módulos Vite, testes A/B com GrowthBook, grande base de conteúdo para SEO (`/interpretacao/lua-em-<signo>`, artigos, `/horoscopo/<signo>`).

**Inferência (não verificada)**
O diário provavelmente cruza cada trânsito ativo com o ponto natal e escolhe um texto pronto por combinação (planeta em trânsito × aspecto × ponto natal), com orbe de ~8°. Isso é coerente com o que aparece no Céu do Momento e com a descrição pública.

**O que adotar e o que fazer diferente**
| Astrolink | CosmoAstral |
|---|---|
| Lista de trânsitos ativos | Manter, mas **ordenar por força** (orbe + planeta) e resumir em Clima + Ação |
| Horóscopo futuro | Já temos `/transits/future`; expor como «próximos dias» e «melhores dias» |
| Mapa extra | Permitir perfil de outra pessoa (também alimenta sinastria) |
| Biorritmo | Fácil e determinístico (ciclos de 23, 28 e 33 dias); candidato à Fase 4 como camada extra |
| Sem numerologia | **Nosso diferencial**: dia/mês/ano pessoal + convergência com o céu |
| Sem Lua fora de curso visível | Já calculamos; destacar como alerta |
| Texto pronto por combinação | Nosso texto sai do JSON do dia e passa pelo guardrail, com fallback em modelos |
| Testes A/B com GrowthBook | Adotar flags simples para testar versões do texto e da tela |
| Páginas públicas para SEO | Criar «Céu de hoje» e «Número do dia» públicos como porta de entrada para o cadastro |
| Cancelamento difícil | Cancelar e excluir conta em 2 cliques |

## 13. SEO: como a página subir no Google

### 13.1 O que a pesquisa mostrou
- A política do Google contra **abuso de conteúdo em escala** não proíbe IA nem páginas geradas por código. Ela atinge muitas páginas com pouco valor, feitas para ranquear. Sem limite numérico publicado. Fonte primária: [guia do Google sobre IA generativa](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content).
- Fontes secundárias (blogs de SEO, de qualidade variável) relatam quedas fortes em sites de páginas-modelo em 2026. Trate os números como indício: [panorama de SEO programático 2026](https://alexcloudstar.com/blog/programmatic-seo-2026-indie-hackers/).
- Conclusão (minha, não do Google): páginas diárias por signo com o mesmo texto trocando só o nome seriam arriscadas. O que se sustenta é **dado real do dia, calculado por nós**, com explicação útil.
- Não consegui fontes primárias sobre Core Web Vitals e schema.org nesta busca. Ao implementar, conferir a documentação oficial do Google Search Central.

### 13.2 Problemas encontrados no site atual (corrigir antes de tudo)
1. **Canonical e sitemap na raiz** (`cosmoastral.com.br`), mas o domínio principal será `www` com a raiz redirecionando. Escolher **um** host canônico e usá-lo em `layout.tsx` (`canonical`, `metadataBase`), `sitemap.ts`, `robots.txt` e Open Graph. Recomendação: `https://www.cosmoastral.com.br`.
2. **Dois sitemaps**: `app/sitemap.ts` e `public/sitemap.xml` (este com data de 2025). Manter só o dinâmico.
3. **`/dashboard` e `/login` no sitemap e liberados no `robots.txt`**: área logada não deve ser indexada. Colocar `noindex` e tirar do sitemap.
4. **`robots.txt`** com regras desnecessárias (`Allow` de .js/.css, `Crawl-delay` ignorado pelo Google). Simplificar.
5. A home usa `changeFrequency: daily` e data de agora em todas as URLs; usar `lastModified` real.

### 13.3 Páginas públicas que podem ranquear (conteúdo único, não modelo)
| Página | Por que é única | Atualização |
|---|---|---|
| `/ceu-de-hoje` | posições, fase da Lua, Lua fora de curso, aspectos do dia, número do dia, tudo calculado por nós | diária |
| `/numerologia/numero-do-dia` | número universal do dia + o que cada dia pessoal pede | diária |
| `/lua/lua-em-<signo>` (12) | o que a Lua em cada signo muda no dia a dia, com calendário das próximas passagens | mensal |
| `/lua/fases` e `/lua/fora-de-curso` | guia + tabela de datas do mês | mensal |
| `/mercurio-retrogrado` | calendário de períodos, com sombras e dicas | por evento |
| `/numerologia/dia-pessoal` e `/ano-pessoal` | calculadora interativa + significado de 1 a 9 | estável |
| Blog | guias longos (como ler seu céu do dia, trânsitos mais fortes) | semanal |

Regras de qualidade: cada página com dado próprio, texto original (nunca copiado), autor e revisor identificados, data de atualização visível, FAQ real, links internos entre elas. **Não** criar milhares de URLs de «horóscopo do dia + signo + data» com o mesmo texto.

### 13.4 Implementação técnica (Next.js 14)
- **Renderização no servidor ou ISR**: `/ceu-de-hoje` com `revalidate` curto; o HTML já sai com o conteúdo (hoje a home é cliente, `landing-client.tsx`, o que dificulta).
- **Metadados por página**: `generateMetadata` com título (até ~60 caracteres), descrição, canonical, Open Graph com imagem por página.
- **Dados estruturados (JSON-LD)**: `Organization`, `WebSite`, `BreadcrumbList` e `FAQPage` nas páginas com FAQ. Validar no Teste de Resultados Esperados do Google.
- **Sitemap dinâmico** com as páginas públicas e `lastModified` real; enviar no Search Console.
- **Desempenho (mobile first)**: LCP abaixo de 2,5 s, CLS abaixo de 0,1, INP abaixo de 200 ms; `next/image`, `next/font` com swap, JS mínimo nas páginas públicas.
- **Acessibilidade e semântica**: um H1 por página, hierarquia de títulos, alt em imagens, texto legível sem JS.
- **URLs**: curtas, em português, sem parâmetros; redirecionamento 301 de raiz para `www`.
- **Idioma**: `lang="pt-BR"` e conteúdo em português do Brasil.

### 13.5 Medição
- Google Search Console (propriedade de domínio, já possível via DNS) e Google Analytics.
- Acompanhar: páginas indexadas versus enviadas, impressões, cliques, posição média, CTR e Core Web Vitals.
- Alerta para «Descoberta, não indexada» em muitas URLs: sinal de baixo valor percebido.
- Meta de 90 dias (a validar): páginas principais indexadas, CWV «bom» no mobile, primeiras impressões orgânicas em «céu de hoje», «número do dia» e «lua fora de curso».

### 13.6 Fases do SEO
| Fase | Entrega |
|---|---|
| S0 (1 dia) | Corrigir §13.2: host canônico, sitemap único, noindex da área logada, robots |
| S1 | `/ceu-de-hoje` e `/numerologia/numero-do-dia` renderizados no servidor, com JSON-LD |
| S2 | Páginas de Lua (12 signos, fases, fora de curso) e calculadora de dia/ano pessoal |
| S3 | Blog e links internos; Search Console e painel de métricas |
| S4 | Ajuste por dados: títulos, CTR, páginas que não indexaram |

## 14. Design mobile

Protótipo navegável em `docs/design/orientacao-diaria-mobile.html` (abrir no navegador). Três telas, com claro e escuro automáticos:
1. **Hoje:** saudação, chips (fase da Lua, Lua fora de curso, Mercúrio), cartão «Clima do dia» com dia/mês/ano pessoal, selo de convergência, ação do dia (fazer e evitar), cinco temas com rótulo, avaliação «foi útil?».
2. **Semana:** faixa de 7 dias com semáforo, melhores dias por tema, avisos e convite ao resumo da manhã por e-mail.
3. **Céu de hoje (público):** página que o Google indexa, com H1 único, resumo, aspectos, FAQ e botão de cadastro.

Princípios: leitura em 5 segundos, navegação inferior com alvos de 44 px, cor sempre acompanhada de rótulo, linguagem sem fatalismo, contraste 4,5:1, sem imagens pesadas.
