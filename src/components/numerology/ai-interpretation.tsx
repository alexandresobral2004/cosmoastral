import React, { useState } from 'react';
import { apiService } from '../../services/api';
import type { NumerologyAiInterpretation } from '../../services/api';
import { AiText } from '../ui/ai-text';

export const AiInterpretation = () => {
  const [result, setResult] = useState<NumerologyAiInterpretation | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);

  const generate = async () => {
    setLoading(true);
    setFailed(false);
    try {
      setResult(await apiService.getNumerologyReportInterpretation());
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="nr-ai" aria-labelledby="nr-ai-title">
      <div className="nr-ai-head">
        <span className="nr-ai-badge" aria-hidden="true">✦</span>
        <div>
          <p className="nr-eyebrow">Leitura integrada</p>
          <h3 id="nr-ai-title" className="nr-section-title">Interpretação da numeróloga (IA)</h3>
        </div>
      </div>
      {!result ? (
        <>
          <p className="nr-text">
            Uma leitura corrida que relaciona os seus números entre si, escrita por IA atuando como numeróloga pitagórica. Ela só pode
            usar os trechos citados neste relatório, e cada afirmação traz a fonte entre parênteses.
          </p>
          <button type="button" className="nr-btn nr-btn-primary" onClick={generate} disabled={loading} aria-busy={loading}>
            {loading ? 'Escrevendo a interpretação…' : 'Pedir a interpretação'}
          </button>
          {failed && (
            <p className="nr-error" role="alert">
              Não foi possível gerar a interpretação agora. Tente novamente.
            </p>
          )}
        </>
      ) : (
        <>
          <div className="nr-ai-body">
            <AiText text={result.interpretacao} />
          </div>
          <p className="nr-cite nr-cite-system">
            Escrita por IA somente a partir dos trechos citados neste relatório; parágrafos sem fonte válida são descartados (
            {result.descartados} descartado{result.descartados === 1 ? '' : 's'}). Se algo parecer fora do que a numerologia diz,
            desconsidere e consulte as seções acima.
          </p>
        </>
      )}
    </section>
  );
};
