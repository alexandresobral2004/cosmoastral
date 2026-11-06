import { useEffect, useState } from 'react';

// Mesmo critério do `today_for()` do backend: o dia é o de Brasília, não o do aparelho.
const FUSO_DO_DIA = 'America/Sao_Paulo';
const CONFERE_A_CADA_MS = 5 * 60 * 1000;

const diaAtual = (): string => new Intl.DateTimeFormat('en-CA', { timeZone: FUSO_DO_DIA }).format(new Date());

/**
 * Data ISO de hoje em Brasília (AAAA-MM-DD). Atualiza ao virar o dia, a cada 5 min,
 * ao voltar para a aba e ao ganhar foco. Só re-renderiza quando o dia muda.
 */
export function useDayKey(): string {
  const [dia, setDia] = useState(diaAtual);

  useEffect(() => {
    const confere = () => setDia((anterior) => {
      const agora = diaAtual();
      return agora === anterior ? anterior : agora;
    });
    const aoVoltarParaAba = () => {
      if (document.visibilityState === 'visible') confere();
    };

    const timer = setInterval(confere, CONFERE_A_CADA_MS);
    document.addEventListener('visibilitychange', aoVoltarParaAba);
    window.addEventListener('focus', confere);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', aoVoltarParaAba);
      window.removeEventListener('focus', confere);
    };
  }, []);

  return dia;
}
