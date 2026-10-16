# DNS de cosmoastral.com.br: registros atuais e migração para o Cloudflare

Levantado em 2026-10-16 direto nos servidores do Registro.br (`a.sec.dns.br`). Registros do Brevo, TXT do Google e DMARC já não existem na zona.

## Registros que precisam existir no Cloudflare (todos **DNS only**, nuvem cinza)

| Tipo | Nome | Valor | Para quê |
|---|---|---|---|
| CNAME | www | t02f6c3l.up.railway.app | site (Railway, serviço cosmoastral) |
| TXT | _railway-verify.www | railway-verify=e611033e9b85c6c71bd0d161654d9fae3370d1736a92582122c1ac9ad5c79fe4 | verificação do Railway |
| CNAME | api | ow5o4397.up.railway.app | API (Railway, serviço backend) |
| TXT | _railway-verify.api | railway- verify=af6308730ccBe40d34859513a5b66e2f160fce51530160ca14c6C96aada86761 | verificação do Railway |
| TXT | resend._domainkey | p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQDJX8cR8zwZyooW6AixXU7vnq+Y5oiK6qi5RV9E2kSKzGMi4yzP1zuD/4YOKXujYrUPkL19UCmrHptE2jsjH10ScrjRjYkJRYoznLf1G5GVqKvPml1v9MyPd2sn17lraV/3Il/DF1rqWidbe0qoPoUB3SLT3+yOyWOeowrDwGFg+QIDAQAB | DKIM do Resend |
| CNAME | send | send.forge.rmta.net | retorno do Resend |
| CNAME | rsend | rsend-sae1.forge.rmta.net | Resend |

Atenção: no `_railway-verify.api` o valor publicado tem um espaço depois de `railway-`. Copie exatamente como está se o Cloudflare não importar sozinho (o `api` já está verificado e funcionando).

## Novos (só no Cloudflare)

| Tipo | Nome | Valor | Observação |
|---|---|---|---|
| A | @ | 192.0.2.1 | **Proxied (nuvem laranja)**, só para o redirecionamento funcionar |
| TXT | _dmarc | v=DMARC1; p=none; rua=mailto:alexandre.rocha@ifce.edu.br | recomendado para entrega de e-mail; ajuste o endereço se quiser |

Regra de redirecionamento (Rules → Redirect Rules): quando o nome do host for `cosmoastral.com.br`, redirecionar (301, preservando o caminho e a consulta) para `https://www.cosmoastral.com.br` + o caminho original.

## Passo a passo

1. Criar conta grátis em cloudflare.com → Add a domain → `cosmoastral.com.br` → plano Free.
2. Conferir os registros que o Cloudflare importou contra a tabela acima; corrigir o que faltar. Deixar todos em **DNS only**, menos o `@`.
3. Criar o `@` A `192.0.2.1` proxied e a regra de redirecionamento.
4. O Cloudflare mostrará dois servidores de nome (algo como `xxx.ns.cloudflare.com`). No Registro.br: Domínios → cosmoastral.com.br → **Alterar servidores DNS** → trocar `a.sec.dns.br` e `c.sec.dns.br` pelos do Cloudflare. Não use DNSSEC no Registro.br antes da troca (se estiver ligado, desligue antes).
5. Esperar a propagação (de minutos a algumas horas). Conferir: `dig +short CNAME www.cosmoastral.com.br`, `dig +short CNAME api.cosmoastral.com.br`, DKIM igual ao da tabela, e `curl -sI https://cosmoastral.com.br` com 301 para o `www`.
6. No Cloudflare: SSL/TLS → modo **Full (strict)**.
7. No Resend, clicar em Verify; no Railway, conferir que `www` e `api` continuam com certificado válido.

## Risco principal
Se um registro ficar de fora, a API (`api`), o site (`www`) ou o e-mail (Resend) para até ser recriado. Por isso a conferência do passo 5 é obrigatória.
