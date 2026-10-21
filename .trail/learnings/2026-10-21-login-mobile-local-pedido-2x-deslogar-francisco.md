---
title: "Login mobile: local pedido 2x, deslogar após Google e falha no /api/auth/google"
author: Francisco
date: 2026-10-21
branch: main
cost: { minutes: 7, tokens: 70432 }
touches:
  - backend/.coverage
  - src/components/location-autocomplete.tsx
  - backend/app/api/auth.py
---

## Decided
Só análise (21/10), nada corrigido ainda. Causas achadas:
- Local pedido 2x: LocationAutocomplete.handleSelect faz setQuery(shortName); o useEffect de busca depende de [query], busca de novo e reabre a lista (src/components/location-autocomplete.tsx:93-135, 161). No GoogleOnboarding o onSelect grava displayName e o efeito [value] também refaz a busca.
- Desloga: JWT expira em 30 min (ACCESS_TOKEN_EXPIRE_MINUTES=30, sem refresh) enquanto o cookie dura 30 dias; e useAuth.checkAuth chama logout() em qualquer falha, porque getCurrentUser engole erro de rede/timeout/502 e devolve null.
- Segurança: POST /api/auth/google (backend/app/api/auth.py:735) confia no email do corpo, sem validar a credencial do Google.
## Tried and ruled out
- Cadastro por e-mail não manda de novo para /onboarding: já envia birth_data.
## Watch out
- O "modal simulado" do Google (handleGoogleModalSubmit) aparece em produção se o GSI não carregar no celular e aceita qualquer e-mail.
