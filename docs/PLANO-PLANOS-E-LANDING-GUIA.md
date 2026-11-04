# Plano de marketing: detalhar os planos e transformar a landing em guia

> Status: proposta para aprovação. Nada aqui foi implementado.
> Fontes de verdade usadas: `backend/app/services/plans.py` (preços e cotas) e a tela de planos atual (captura de 03/11/2026).

## 1. Diagnóstico rápido

**O que a tela de planos comunica hoje**
- Três cards com preço e três a quatro bullets cada.
- Os bullets são rótulos de funcionalidade ("Revolução solar e sinastria", "Dívidas cármicas"), não resultados.
- Nenhuma cota aparece, exceto no Mestre (300 mensagens/mês de chat).
- Termos como "sinastria", "revolução solar" e "dívidas cármicas" não são explicados. Quem não conhece astrologia não sabe se aquilo é para ele.
- Não há comparação lado a lado, nem prova social, nem garantia, nem resposta às dúvidas comuns.

**Problema central:** a pessoa não sente falta do que não entende. O site precisa primeiro mostrar o valor do conhecimento (o mapa como guia de decisões), e só depois vender os níveis.

**Dados do próprio produto que ajudam a vender** (do `plans.py`):

| Plano | Preço/mês | Gerações de IA/mês | Chat/mês | Diferencial |
|---|---|---|---|---|
| Gratuito | R$ 0 | 3 | — | Blog, guia, cálculo do mapa e da numerologia |
| Essencial | R$ 14,90 | 30 | — | Interpretação do mapa natal (planetas e nodos), numerologia completa, texto do dia por e-mail |
| Completo | R$ 29,90 | 100 | — | Tudo do Essencial + revolução solar, sinastria, dívidas cármicas |
| Mestre | R$ 59,90 | 100 | 300 | Tudo do Completo + chat com o seu mapa astral e numerológico |

Pontos a conferir: o código reduz as cotas nos primeiros 7 dias da assinatura paga. Isso precisa aparecer para a pessoa (ver seção 3.4), senão vira surpresa.

## 2. Posicionamento

**Promessa:** "Entenda o que o seu mapa e o seu nome dizem sobre a sua fase de vida, e decida com mais clareza."

**Papel do site:** guia de orientação, não oráculo. Explica os conceitos, mostra o que é pessoal no seu mapa e indica o próximo passo. Isso reforça confiança e evita promessas de previsão certa.

**Tom:** acolhedor, claro e sem jargão. Cada termo técnico vem com uma frase de tradução ("Sinastria: como o seu mapa conversa com o de outra pessoa, útil para relações e sociedades").

**Público e dor (personas a validar com dados reais):**
1. **Curiosa do dia a dia:** quer entender o horóscopo além do signo solar. Entra pela busca ou por um post. Precisa de conteúdo gratuito de qualidade e de um motivo para voltar.
2. **Pessoa em decisão:** mudança de emprego, relacionamento, mudança de cidade. Quer uma leitura pessoal e um guia para pensar. Candidata natural ao Essencial ou Completo.
3. **Estudante ou praticante:** já conhece astrologia ou numerologia e quer aprofundar, comparar mapas, fazer sinastria. Candidata ao Completo ou Mestre.

## 3. Planos: detalhamento proposto

Regra de escrita para cada plano: **resultado para a pessoa primeiro, funcionalidade depois.** Cada item deve responder "o que eu vou conseguir fazer ou entender?".

### 3.1 Essencial (R$ 14,90/mês): "Entenda o seu mapa"
**Para quem:** primeira assinatura, pessoa curiosa que quer uma leitura pessoal.
**Promessa:** entender quem você é no seu mapa natal, sem precisar aprender astrologia.

Itens (com resultado):
- **Interpretação do seu mapa natal:** o significado dos seus planetas e nodos, em linguagem simples. *Resultado:* você sabe o que cada parte do seu mapa diz sobre você.
- **Numerologia completa:** número de vida, expressão e demais números do seu nome e data. *Resultado:* um retrato complementar, com a mesma clareza.
- **Texto do dia por e-mail:** uma leitura curta todo dia, com a energia do dia para você. *Resultado:* um motivo para abrir o e-mail e voltar ao site.
- **Cota:** 30 gerações de interpretação por IA por mês.

### 3.2 Completo (R$ 29,90/mês): "Entenda os seus ciclos e as suas relações"
**Para quem:** pessoa que já usa o Essencial e quer olhar para o tempo e para as relações.
**Promessa:** entender em que momento você está e como se relaciona com outras pessoas.

Itens (com resultado; a cota e o diferencial frente ao Essencial precisam aparecer no card):
- **Tudo do Essencial.**
- **Revolução solar:** o tema do seu ano astrológico, para planejar o que o ano pede. *Resultado:* um mapa do ano para decidir com antecedência.
- **Sinastria:** a comparação entre o seu mapa e o de outra pessoa. *Resultado:* entender pontos de atrito e de afinidade em relações, de amor, amizade ou sociedade.
- **Dívidas cármicas:** a leitura dos temas que se repetem e pedem atenção. *Resultado:* identificar padrões que se repetem na sua vida. Explicar com cuidado: é uma leitura simbólica de autoconhecimento, não um diagnóstico.
- **Cota:** 100 gerações de interpretação por IA por mês.

### 3.3 Mestre (R$ 59,90/mês): "Converse com o seu mapa"
**Para quem:** estudante, praticante ou quem quer tirar dúvidas específicas sobre o próprio mapa.
**Promessa:** um espaço para perguntar e receber respostas baseadas no seu mapa e na sua numerologia.

Itens:
- **Tudo do Completo.**
- **Chat com o seu mapa astral e numerológico:** perguntas livres, com respostas ancoradas no seu mapa. *Resultado:* tirar a dúvida na hora, sem precisar buscar em vários lugares.
- **Cota:** 300 mensagens de chat por mês, além das 100 gerações de interpretação.

Observação: o Mestre é o plano de maior margem. Vale o destaque visual ("mais escolhido" ou "para quem quer aprofundar"), a ser validado com dados de conversão.

### 3.4 Itens transversais (para todos os cards)
- **Cotas explícitas:** número de gerações e de mensagens em cada card. Hoje só o Mestre tem número.
- **Período de adaptação (confirmado no código: `EARLY_QUOTA_FACTOR = 0.3`):** nos primeiros 7 dias da assinatura paga, a cota vale 30%. Valores que aparecem para o cliente nesse período:
  - Essencial: 30 → 9 gerações de IA
  - Completo: 100 → 30 gerações de IA
  - Mestre: 100 → 30 gerações de IA e 300 → 90 mensagens de chat
  - Depois dos 7 dias, a cota volta ao valor cheio. A regra existe para o direito de desistir da compra online (`REGRET_DAYS = 7` em `plans.py`).
- **Cancelamento:** informar como cancelar, em uma frase, perto do botão. A regra de cancelamento precisa ser confirmada no código antes de publicar.
- **Comparação lado a lado:** tabela com os quatro planos (Gratuito incluído), com os itens marcados por plano.
- **Gratuito como porta de entrada:** o card do plano gratuito precisa existir na tela de planos, com o que a pessoa ganha sem pagar.

### 3.5 Texto de cada card (modelo)
```
Essencial — R$ 14,90/mês
Entenda o seu mapa.
✓ Interpretação do seu mapa natal (planetas e nodos)
✓ Numerologia completa do seu nome e da sua data
✓ Texto do dia no seu e-mail
✓ 30 interpretações por IA por mês
[Começar com o Essencial]
```

## 4. Landing page: o site como guia de orientação

A landing deve ensinar antes de vender. A ordem proposta:

1. **Hero:** pergunta que a pessoa já faz para si mesma, com a promessa de resposta guiada.
   - Título: "O que o seu mapa diz sobre o seu momento?"
   - Subtítulo: "Um guia para entender a astrologia e a numerologia do seu jeito, sem jargão e sem previsões fechadas."
   - CTA principal: "Calcular meu mapa grátis". CTA secundário: "Ver os planos".

2. **Mini leitura gratuita (prova de valor):** o visitante informa a data de nascimento e recebe uma leitura curta do seu signo e do seu número de vida.
   - Status: o plano do mini mapa existe, mas ainda aguarda decisões de produto (ver `docs/` e a learning de 17/10). Enquanto isso, usar o cálculo gratuito já existente.

3. **Conteúdo guia (SEO e confiança):** blocos curtos que explicam os conceitos e linkam para as páginas do guia de astrologia (`/guia-astrologia`, já publicado com os 12 signos, 12 casas e os planetas).
   - "O que é o mapa astral?" com exemplos.
   - "Os 12 signos e as casas" com link para cada página.
   - "Numerologia: o que o seu nome e a sua data revelam."
   - Regra: cada página precisa ter conteúdo próprio, não texto-modelo repetido. Páginas "horóscopo + signo + data" com texto genérico são risco de conteúdo duplicado e de penalidade no Google.

4. **Teaser do dia:** número do dia ou energia do dia, com CTA para o texto diário no e-mail. Já existe conteúdo pronto em `src/content/numero-do-dia.ts`.

5. **Como funciona (3 passos):** informe a data e a hora de nascimento; receba a leitura; aprofunde com um plano.

6. **Planos:** a tabela comparativa da seção 3.4, com o Gratuito como primeiro passo.

7. **Confiança:** depoimentos reais (ainda não há; não inventar), número de mapas calculados (só se for verdadeiro e atualizado), disclaimer claro: "Conteúdo de autoconhecimento e entretenimento. Não substitui orientação médica, financeira ou jurídica."

8. **FAQ:** cinco a sete perguntas que travam a compra. Exemplos: "Preciso saber a hora exata do nascimento?", "Posso cancelar quando quiser?", "Os dados são usados para outra coisa?" (responder conforme a política de privacidade, LGPD).

9. **Rodapé:** links para o guia, o blog e a política de privacidade.

## 5. Marketing: canais e conteúdo

- **Busca orgânica:** o guia de astrologia é o principal ativo. Cada página do guia atende uma pergunta real ("o que é ascendente", "o que é sinastria"). Medir impressões e cliques no Search Console.
- **Conteúdo recorrente:** texto do dia e numerologia do dia alimentam redes sociais e o e-mail. Mesmo conteúdo, formatos diferentes.
- **E-mail:** a sequência de boas-vindas ensina um conceito por dia durante uma semana e termina com o convite para o Essencial. Depois, o texto do dia mantém o hábito.
- **Anúncios:** só depois de validar a landing com tráfego orgânico ou pequeno orçamento de teste. Medir custo por cadastro e custo por assinatura.

## 6. Como medir

| Métrica | Como medir | Meta inicial (a validar) |
|---|---|---|
| Visitante → cadastro | Eventos de cadastro sobre visitas à landing | definir após 2 semanas de baseline |
| Cadastro → plano pago | Assinaturas sobre cadastros | definir após baseline |
| Plano pago → 2º mês | Renovação | definir após baseline |
| Clique no CTA dos planos | Evento no botão de cada card | acompanhar por plano |
| Cancelamento nos primeiros 7 dias | Assinaturas canceladas | queda após explicar o período de adaptação |

Testes A/B sugeridos (um de cada vez):
1. Hero com a pergunta versus hero com a promessa de resultado.
2. Plano Mestre com ou sem destaque visual.
3. Card do Essencial com ou sem a frase de resultado.

## 7. Cronograma proposto

**Fase 1 (semana 1): conteúdo e textos**
- Reescrever os cards dos planos (seção 3) e a tabela comparativa.
- Escrever a seção "O que é o mapa astral?" e os três blocos do guia.
- Revisar termos técnicos com uma frase de tradução cada.

**Fase 2 (semana 2): landing**
- Montar a landing na ordem da seção 4.
- Incluir FAQ, disclaimer e links do guia.
- Checar responsividade (telefone primeiro) e acessibilidade.

**Fase 3 (semana 3): medição e lançamento**
- Configurar os eventos de medição (seção 6).
- Publicar e acompanhar 2 semanas de baseline antes de qualquer teste A/B.

**Fase 4 (depois): e-mail e anúncios**
- Sequência de boas-vindas.
- Anúncios de teste com orçamento pequeno.

## 8. Decisões (aprovadas em 03/11/2026)

1. **Preços e cotas:** mantidos R$ 14,90 / R$ 29,90 / R$ 59,90 e as cotas atuais.
2. **Plano gratuito na tela de planos:** sim, como primeiro card. Mostra uma demonstração simples do mapa astral e do mapa numerológico, para a pessoa ver o formato antes de pagar.
3. **Mini leitura gratuita:** usar o plano do mini mapa já implementado (`/blog/mapa-astral-gratis` e `/blog/numerologia-gratis`, com confirmação por e-mail). Ver a learning de 17/10.
4. **Cancelamento e período de adaptação de 7 dias:** aprovados. O texto exato ainda precisa ser escrito e conferido com o código antes de publicar.
5. **Depoimentos:** não há clientes que autorizem nomes ou relatos agora. A landing sai sem a seção de depoimentos e ela entra depois, quando houver autorização.
6. **Destaque visual do Mestre:** aprovado.

**Consequências para o plano:**
- A seção 4, item 2 (mini leitura) passa a apontar para o mini mapa implementado, não para o cálculo genérico.
- O card gratuito (seção 3.4) precisa de uma demonstração visual do mapa astral e do mapa numerológico, em versão simplificada.
- A seção 4, item 7 (confiança) fica sem depoimentos. Mantém o disclaimer e o número de mapas, se for verdadeiro e atualizado.
- Antes de publicar, o texto do cancelamento e do período de 7 dias precisa ser escrito e conferido com `backend/app/services/plans.py`.
- **Ressalva na landing (obrigatória):** o card do Mestre mostra "300 mensagens/mês" com a nota "nos primeiros 7 dias, 90 mensagens". O mesmo vale para as gerações de IA dos planos pagos. Sem essa nota, o cliente percebe menos cota na primeira semana e pede reembolso.
- **Pendência:** a landing só pode publicar o número cheio junto com essa ressalva, ou ajustar o número se a regra mudar.

## 8.1 Textos prontos: cancelamento e período de 7 dias

Conferidos com `backend/app/api/billing.py` (endpoint `POST /api/billing/cancel`) e `backend/app/services/plans.py`.

**Ao lado do botão de assinatura (resumo):**
> Cancele quando quiser. Nos primeiros 7 dias, você pode desistir e receber o reembolso. Depois disso, o plano segue até o fim do período já pago, sem novas cobranças.

**Página ou FAQ (texto completo):**

> **Posso cancelar? E o reembolso?**
> Sim. Você pode cancelar a qualquer momento, pela sua conta, em "Assinatura".
>
> - **Nos primeiros 7 dias após a assinatura:** você tem direito de desistir. Ao cancelar, o acesso ao plano encerra na hora e o valor pago é reembolsado. O reembolso é processado pela nossa equipe no Mercado Pago. Não informamos prazo fixo, porque depende da operadora do seu cartão.
> - **Depois dos 7 primeiros dias:** não há reembolso. O plano continua disponível até o fim do período já pago e não haverá novas cobranças.
>
> Nos primeiros 7 dias, a cota de gerações de IA e de mensagens do chat vale 30% do valor mensal. Depois, volta ao valor cheio.

**Nota para a landing (ressalva obrigatória do item 8):**
> Nos primeiros 7 dias, a cota vale 30%: Essencial 9 gerações de IA; Completo 30 gerações de IA; Mestre 30 gerações de IA e 90 mensagens de chat.

**Pontos a confirmar antes de publicar:**
- O reembolso depende de ação manual no painel do Mercado Pago. Se você quiser prazo garantido na landing, é preciso combinar um prazo com quem faz o reembolso.
- A regra de "7 dias" conta a partir da autorização da assinatura (`authorized_at`), não da data da compra da página. O texto usa "após a assinatura", que cobre as duas leituras.

## 9. Riscos

- **Promessa exagerada:** palavras como "previsão", "vai acontecer" ou "garantido" geram reclamação e risco legal. Usar sempre "leitura", "tendência" e "orientação".
- **Conteúdo duplicado:** páginas de guia com texto-modelo perdem ranking. Cada página precisa de texto próprio.
- **Jargão sem tradução:** o visitante sai sem entender e não compra.
- **Cotas sem explicação:** o período de 7 dias sem aviso gera estorno e má avaliação.
- **Dados de nascimento:** tratar com cuidado, com consentimento e política clara (LGPD).
