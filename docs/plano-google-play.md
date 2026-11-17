# Plano: CosmoAstral na Google Play

Estado atual (levantado no código em 2026-11-17):
- Frontend Next.js (`app/`) com PWA: `app/manifest.ts` (nome CosmoAstral, ícones 192/512 e maskable 512, `display: standalone`), `public/sw.js`, `public/offline.html`.
- Login com Google (`app/login/page.tsx`).
- Assinaturas pagas via Mercado Pago (`backend/app/services/mercadopago_service.py`, `backend/app/api/billing.py`, planos em `backend/app/services/plans.py`).
- Não há página de política de privacidade nem fluxo de exclusão de conta no app (busca sem resultado).
- `gtag` (analytics) carregado em `app/layout.tsx`.

## Decisão que bloqueia o resto: como a assinatura será cobrada no app

Google Play exige Google Play Billing para conteúdo digital consumido dentro do app. Se o app Android abrir o checkout do Mercado Pago para vender o plano, a submissão tende a ser recusada.

Opções:
1. **Recomendado para o primeiro lançamento:** app gratuito, com as funções básicas. A assinatura fica no site, e o app não mostra preço nem botão de compra. Confirmar a regra vigente de "link externo" para o Brasil antes de publicar.
2. **Assinatura dentro do app:** criar os planos no Play Console e integrar Google Play Billing. Exige uma camada nativa (Capacitor com plugin de billing, ou RevenueCat). Mais trabalho, e o backend precisa validar as compras da Google.
3. **Ambas:** Play Billing no Android e Mercado Pago no site. Custo de manutenção maior.

## Caminho técnico: TWA (Trusted Web Activity)

O app Android é um invólucro do site em Chrome Custom Tabs, e o PWA atual já serve de base. Ferramentas: Bubblewrap (CLI do Google) ou PWABuilder.

Alternativa: Capacitor, que é mais trabalhoso mas dá acesso a billing e a APIs nativas. Só vale a pena se a opção 2 ou 3 acima for escolhida.

Risco: o Google rejeita apps que são só um site embrulhado ("minimum functionality"). Para passar, o app precisa de valor próprio: notificações, acesso offline ao mapa salvo, atalhos, widget ou tela de "céu de hoje". Dá para avaliar isso antes de gastar tempo com o empacotamento.

## Pré-requisitos de conta

- Conta de desenvolvedor no Google Play Console (taxa única de US$ 25).
- Verificação de identidade da conta.
- Contas pessoais criadas após 2023 precisam de **closed testing com pelo menos 12 testadores que usem o app por 14 dias seguidos** antes de liberar a produção. Confirmar a regra vigente no momento da submissão.
- Decidir o nome do pacote Android, por exemplo `com.cosmoastral.app`. Depois de publicado, não dá para trocar.
- Keystore de upload guardado fora do repositório, e inscrição no Play App Signing.

## Trabalho no código (antes do empacotamento)

1. **Página de política de privacidade** (`/privacidade`) em pt-BR, com URL pública. Cobrir dados de nascimento, nome, e-mail, pagamento (via Mercado Pago), analytics (gtag) e a base legal da LGPD.
2. **Exclusão de conta:** endpoint no backend e tela no app, além de uma URL pública que o Play Console pede. Hoje isso não existe. Também é exigência da LGPD.
3. **Página de termos de uso** e aviso de que o conteúdo é entretenimento e não é aconselhamento médico, psicológico ou financeiro.
4. **Auditoria do PWA** (Lighthouse, aba PWA): manifest, ícones, `start_url`, service worker e tela offline.
5. **`/.well-known/assetlinks.json`** em `public/.well-known/`, com a impressão digital SHA-256 da chave de assinatura. Sem isso o app abre com barra de endereço do Chrome. Confirmar que os rewrites do `next.config.mjs` não interceptam esse caminho.
6. **Conta de teste** para o revisor do Google, com instruções de acesso no Play Console. O login é via Google, então o revisor precisa de uma forma de entrar sem depender da conta dele.

## Empacotamento

1. Gerar o projeto TWA com Bubblewrap apontando para o manifest de produção.
2. Gerar o AAB (App Bundle) assinado com a chave de upload.
3. Configurar splash, cor da barra de status (`theme_color`), ícone adaptativo e comportamento do botão Voltar.
4. Testar login com Google dentro da TWA, abertura de links externos e Mercado Pago (se a opção 1 não for escolhida).
5. Confirmar o API alvo (`targetSdkVersion`) exigido na data da submissão. Google exige um nível recente.

## Ficha da loja (Play Console)

- Título (até 30 caracteres): "CosmoAstral: mapa astral".
- Descrição curta (até 80) e completa (até 4000), em pt-BR.
- Ícone 512×512, imagem de destaque 1024×500, pelo menos 2 capturas de tela de celular.
- Classificação de conteúdo (questionário IARC).
- Público-alvo: não é criança. Declarar que não há anúncios, se for o caso.
- Formulário "Segurança dos dados": listar nome, data de nascimento, e-mail, dados de pagamento, identificadores de analytics.
- Acesso ao app: credenciais do revisor.
- URL da política de privacidade e URL de exclusão de conta.

## Testes e lançamento

1. Teste interno com a equipe.
2. Closed testing com 12 ou mais testadores por 14 dias.
3. Revisão e produção. A revisão costuma levar de alguns dias a uma semana, e pode haver novas perguntas.
4. Depois de publicado, mudanças de conteúdo feitas no site entram no app na hora. Mudanças no manifest, no ícone ou no pacote exigem nova versão na loja.

## Pós-lançamento

- Monitorar Android vitals (falhas, ANR) e as avaliações.
- Criar um canal de suporte visível na ficha da loja.
- Versionar o `versionCode` do AAB a cada build.

## Cronograma estimado

| Fase | Duração |
|---|---|
| Decisão de monetização e avaliação de valor do app | 1 semana |
| Política de privacidade, exclusão de conta, termos | 1–2 semanas |
| Auditoria PWA e assetlinks | 2–3 dias |
| Empacotamento TWA e testes em aparelho | 1 semana |
| Conta, verificação e closed testing (14 dias) | 3–4 semanas em paralelo |
| Ficha da loja e revisão | 1 semana |

Tempo total até a produção: cerca de 6 a 8 semanas, dominado pelo período de closed testing.

## Decisões tomadas

1. Monetização: opção 1 (app gratuito; assinatura só no site). Resposta "sim" tomada como aceite da recomendação.
2. Pacote Android: `com.cosmoastral.app`. Nome: CosmoAstral.
3. Testadores: 12 disponíveis para o closed testing.

## Fase A: inventário de dados

Levantado no código em 2026-11-17 com `grep -n` nos arquivos citados. Alimenta a política de privacidade e o formulário "Segurança dos dados" do Play Console. Base legal: sugestão a validar com o jurídico. "Atual" descreve o código; "Sugerida" é proposta.

| Dado | Onde fica | Finalidade | Base legal LGPD (sugerida) | Serviço externo que recebe | Retenção atual / sugerida |
|---|---|---|---|---|---|
| E-mail do usuário | `User.email` (`backend/app/models/database.py:29`) | Login e contato | Execução de contrato (art. 7, V) | Resend (código de verificação, `email_service.py:76`) | Atual: enquanto a conta existir. Sugerida: apagar na exclusão da conta |
| Nome | `User.name` (database.py:31) | Saudação e mapa | Execução de contrato (art. 7, V) | Google (login), provedor de IA e Jev (`jev_service.py:216`) | Atual: enquanto a conta existir. Sugerida: apagar na exclusão |
| Senha (hash) | `User.password_hash` (database.py:30) | Login por senha (contas sem Google) | Execução de contrato | Nenhum | Atual: enquanto a conta existir. Sugerida: apagar na exclusão |
| Flags da conta: e-mail verificado, admin, último login, boas-vindas vistas | `User` (database.py:35, 36, 46, 47, 50) | Controle de acesso e funcionamento | Execução de contrato; legítimo interesse (art. 7, IX) para logs de acesso | Nenhum | Atual: enquanto a conta existir. Sugerida: apagar na exclusão |
| Cadastro pendente: e-mail, nome, hash da senha, código e dados do mapa em JSON | `PendingRegistration` (database.py:12–20) | Concluir cadastro com verificação | Execução de contrato | Resend (código) | Atual: removido só ao refazer o cadastro (`auth.py:113`). Não achei rotina de expiração. Sugerida: apagar após expirar o código |
| Nome do mapa, data, hora, local de nascimento, latitude e longitude | `BirthChart` (database.py:64–69) | Mapa astral | Execução de contrato | Provedor de IA (o prompt traz `MAPA ASTRAL de {nome} (nasceu em {data})`, `chat_service.py:78`). Nominatim recebe só o texto digitado no local (`location-autocomplete.tsx:114`) | Atual: enquanto a conta existir (cascata ao apagar usuário). Sugerida: idem |
| Mapa numerológico: hash da entrada e texto gerado | `NumerologyPart` (database.py:111, 112) | Interpretação numerológica | Execução de contrato | Provedor de IA | Atual: enquanto a conta existir. Sugerida: idem. Colunas de texto não conferidas uma a uma |
| Interpretações: hash da entrada e texto gerado | `UserInterpretation` (database.py:201, 202) | Cache por usuário | Execução de contrato | Provedor de IA | Atual: enquanto a conta existir. Sugerida: idem |
| Orientação do dia (JSON com ciclos, céu e temas) | `DailyGuidance` (database.py:220, 221) | Orientação diária | Execução de contrato | Provedor de IA e Jev (`daily_guidance_text.py`) | Atual: enquanto a conta existir. Sugerida: apagar valores antigos em prazo curto |
| Mensagens do chat (pergunta e resposta, fontes) | `ChatMessage` (database.py:146–148) | Chat com o mapa | Execução de contrato | Provedor de IA e Jev (`check_chat_answer`, `jev_service.py:132`, até 2.500 caracteres de resposta e 7.000 de dados do mapa) | Atual: até o usuário limpar a conversa (commit e34ca6c), ou a conta ser apagada. Sugerida: idem |
| Contador de perguntas por mês | `ChatUsage` (database.py:158–160) | Cota do plano | Execução de contrato | Nenhum | Atual: enquanto a conta existir. Sugerida: idem |
| Contador de gerações de IA por mês | `AiUsage` (database.py:169–171) | Cota do plano | Execução de contrato | Nenhum | Atual: enquanto a conta existir. Sugerida: idem |
| Registro de chamada à IA: modelo, tokens, finalidade | `AiCall` (database.py:179, 182–186) | Custo real de IA | Legítimo interesse (art. 7, IX) | Nenhum (log interno) | Atual: `user_id` vira NULL ao apagar usuário (`SET NULL`), e não achei rotina de limpeza. Sugerida: apagar após 12 meses |
| E-mail, nome, data, hora e local dos leads de mini mapa | `ReadingLead` (database.py:305–310) | Mapa gratuito e captação, com confirmação do e-mail | Consentimento (art. 7, I) | Resend, se o e-mail de confirmação for enviado por ele (não confirmei em `readings.py:176`) | Atual: sem rotina de limpeza encontrada. Sugerida: apagar leads não confirmados após prazo curto |
| Indicação de novidades do lead | `ReadingLead` (campo de opt-in, perto de database.py:313) | Envio de novidades | Consentimento (art. 7, I) | Nenhum | Atual: não conferido nesta busca. Sugerida: manter até revogação |
| Preferência do resumo diário por e-mail (ligado ou não, último envio) | `DailyEmailPref` (database.py:230–232) | Envio de resumo | Consentimento (art. 7, I) | Resend (`daily_email_service.py:78`) | Atual: enquanto a conta existir. Sugerida: apagar na exclusão |
| Assinatura: e-mail do pagador, valor, ID de pré-autorização, data da 1ª autorização | `Subscription` (database.py:130–134) | Cobrança e arrependimento de 7 dias | Execução de contrato; obrigação legal (art. 7, II) para registros fiscais | Mercado Pago (`billing.py:112, 117`; `mercadopago_service.py:103–126`) | Atual: sem rotina de limpeza. Sugerida: manter pelo prazo fiscal, a definir pelo jurídico |
| Endpoint, chaves e user agent de notificação push | `PushSubscription` (database.py:282–291) | Notificação diária | Consentimento (permissão do navegador) | Serviço de push do navegador, via Web Push (`push_service.py:28–34`) | Atual: removido quando a entrega falha (`push_service.py:77`). Sugerida: idem, e apagar na exclusão |
| ID do Google e dados do token | Token validado em `auth.py:655–669`. Não há coluna `google_id` (database.py:32–33) | Login com Google | Execução de contrato | Google (verificação do token) | Atual: não guardado além de e-mail e nome. Sugerida: idem |
| Token de sessão | `localStorage` com a chave `auth_token` (`src/services/api/http-client.ts:63`). No modo cookie, cookie httpOnly | Manter a sessão | Execução de contrato | Nenhum | Atual: até logout ou expiração (`ACCESS_TOKEN_EXPIRE_MINUTES`). Sugerida: idem |
| Respostas de IA guardadas por hash do pedido | `LLMCacheEntry` (database.py:90–97), `ai_cache.py` | Reuso de respostas (economia de IA) | Execução de contrato | Nenhum (o hash é gerado a partir do prompt, que pode conter nome e data) | Atual: sem limpeza encontrada. Sugerida: apagar após prazo curto, ver notas abaixo |
| Dados de navegação (gtag) | `app/layout.tsx:167–171`, só se `NEXT_PUBLIC_GA_ID` estiver definido | Análise de uso | Consentimento (art. 7, I), a confirmar | Google Analytics | Atual: depende da configuração do Google. Sugerida: decidir (ver pendências) |
| sem dado pessoal (`BlogArticle`, `backend/app/models/database.py:236`) | `backend/app/models/database.py:236` | Artigos públicos do blog (título, resumo, seções, fontes, origem da curadoria) | Não se aplica | Não conferido | Não se aplica |
| sem dado pessoal (`BlogImage`, `backend/app/models/database.py:260`) | `backend/app/models/database.py:260` | Capa WebP do artigo e hash do prompt | Não se aplica | Não conferido | Não se aplica |
| sem dado pessoal (`BlogRun`, `backend/app/models/database.py:270`) | `backend/app/models/database.py:270` | Trava e histórico do robô de artigos (datas, contagens, motivos de descarte) | Não se aplica | Não se aplica | Não se aplica |
| sem dado pessoal (`Horoscope`, `backend/app/models/database.py:320`) | `backend/app/models/database.py:320` | Horóscopo público por signo solar (sem `user_id`) | Não se aplica | Provedor de IA e Jev (`backend/app/models/database.py:323`) | Não se aplica |

Notas sobre os pontos em aberto:
- `rag_learning_service.py`: `save_interpretation` grava `learned_interpretations.json` e `learning_metadata.json` em `backend/rag_learning/`. O texto da interpretação e a `query` vão para o arquivo. Não há chamada a esse método no código ativo; a única ocorrência está em `interpretation.py.bak`. Hoje ele não grava nada. Se for ativado, a `query` pode conter o mapa do usuário. O arquivo não guarda `user_id`, mas o texto pode citar nome ou dados do mapa.
- `llm_cache` (`LLMCacheEntry`, `ai_cache.py`): a chave é o SHA-256 do pedido inteiro (prompts, provedor, parâmetros). O prompt pode conter nome e data do mapa, mas a chave é um hash e não guarda `user_id`. O campo `response` guarda o texto da IA, que pode citar o nome do usuário. A expiração é checada na leitura (`ai_cache.py:37`), mas não achei código que apague as linhas antigas.
- Provedor de IA padrão: `AI_PROVIDER = "groq"` (`backend/app/core/config.py:93`). Os outros provedores são opcionais, e a escolha muda para quem recebe o texto. Não conferi o contrato de tratamento de dados de cada provedor.

### Decisões pendentes do usuário

1. Controlador e encarregado (DPO): quem é o controlador (pessoa física ou CNPJ) e quem responde pelos pedidos de titulares. Contato público.
2. Retenção de registros de pagamento: prazo a adotar para `Subscription`.
3. `payer_email` em claro ou com hash: hoje é gravado em claro (`database.py:131`). O Mercado Pago recebe o e-mail em claro (`billing.py:112`), então o hash só vale para o nosso banco.
4. Google Analytics no app: manter, remover, ou ligar só com consentimento (banner).
5. Idade mínima para uso: definir o corte e como a política trata menores.
6. Revisão jurídica da política de privacidade e dos termos de uso.
7. `manifest.id` para o TWA: definir o valor antes de gerar o pacote.

### Pontos não confirmados

- Colunas de texto de `NumerologyPart` e `UserInterpretation`: não conferi uma a uma.
- Se `ReadingLead` manda o e-mail de confirmação pelo Resend.
- Existência de rotinas de limpeza para `PendingRegistration`, `AiCall`, `ReadingLead` e `llm_cache`: não achei nenhuma na busca.
- Prompts de numerologia, interpretação e orientação diária: confirmei só o chat (`chat_service.py:78`) quanto a nome e data no prompt.
