---
title: "Login mobile corrigido: Google só por credencial, sessão só cai em 401, local escolhido uma vez"
author: Francisco
date: 2026-10-21
branch: main
cost: { minutes: 13, tokens: 282537 }
touches:
  - "__tests__/components/auth/auth-portal.test.tsx"
  - "__tests__/hooks/useAuth.test.tsx"
  - "__tests__/services/api-auth.test.ts"
  - backend/.coverage
  - backend/.env.example
  - backend/app/api/auth.py
  - backend/app/core/config.py
  - backend/tests/unit/test_auth_login.py
  - src/components/auth-portal.tsx
  - src/components/google-onboarding.tsx
---

## Decided
- POST /api/auth/google recebe só `credential`; decode_google_credential (backend/app/api/auth.py) valida com GOOGLE_CLIENT_ID. Sem client ID: fora de produção lê o payload (dev/testes); em produção (RAILWAY_ENVIRONMENT ou PRODUCTION=true) responde 503. Rejeita email_verified=false. A resposta traz email e nome, então o front faz uma chamada só (verifyGoogleToken saiu do fluxo).
- JWT agora tem exp de 30 dias (ACCESS_TOKEN_EXPIRE_MINUTES = 43200, igual ao cookie).
- Sessão: http-client lança ApiError com status; getCurrentUser devolve null só em 401/403 e getUserBirthChart só em 404/401/403. useAuth.checkAuth repete 3 vezes (800 ms, 1,6 s) e só chama logout() em 401/403.
- LocationAutocomplete ignora busca para o texto vindo de seleção e para o valor inicial; Enter escolhe a primeira sugestão; formulários gravam shortName.
- BirthTimeField (type="time" + "Não sei a hora" = 12:00) usado no cadastro, onboarding e onboarding Google.
- Modal simulado do Google removido; se o GSI não carregar em 8 s aparece o botão próprio, que reinjeta o script.
## Tried and ruled out
- O aprendizado de 21/10 cedo dizia que o JWT vencia em 30 min: errado, create_access_token não punha exp nenhum. O "desloga" vinha do logout em qualquer erro de rede.
## Watch out
- Front e backend precisam subir juntos: o backend novo recusa o corpo antigo {email,name,google_id} (422).
- Conferir GOOGLE_CLIENT_ID no Railway antes do deploy, senão o login Google dá 503.
- iOS dá zoom em input < 16px: .login-page-container input[type=...] define 14px e vence .login-input-figma; a regra de 16px no @media (max-width: 640px) cobre os dois seletores.
- As 12 falhas de test_auth_login.py no container vêm de EMAIL_VERIFICATION_ENABLED desligado (já existiam).
