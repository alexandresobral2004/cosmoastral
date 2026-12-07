import { API_BASE_URL, AUTH_MODE, HttpClient } from './http-client';
export { ApiError, isAuthError } from './http-client';
import { createAuthApi } from './auth-api';
import { createInterpretationApi } from './interpretation-api';
import { createNumerologyApi } from './numerology-api';
import { createSolarReturnApi } from './solar-return-api';
import { createTransitsApi } from './transits-api';
import { createDailyGuidanceApi } from './daily-guidance-api';
import { createPushApi } from './push-api';
import { createAdminApi } from './admin-api';
import { createChatApi } from './chat-api';
import { createBillingApi } from './billing-api';

export * from './types';
export * from './daily-guidance-api';
export * from './chat-api';
export * from './billing-api';

/**
 * Fachada única da API: os componentes continuam chamando `apiService.metodo()`,
 * mas cada domínio vive no seu arquivo e compartilha o mesmo cliente HTTP.
 */
const http = new HttpClient();

export const apiService = {
  ...createAuthApi(http),
  ...createInterpretationApi(http),
  ...createTransitsApi(http),
  ...createSolarReturnApi(http),
  ...createNumerologyApi(http),
  ...createDailyGuidanceApi(http),
  ...createPushApi(http),
  ...createAdminApi(http),
  ...createChatApi(http),
  ...createBillingApi(http),
  hasSession: () => http.hasCredentials(),
};

export type ApiService = typeof apiService;
export { API_BASE_URL, AUTH_MODE };
