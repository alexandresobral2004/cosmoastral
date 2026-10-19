import React, { useCallback, useEffect, useState } from 'react';
import { apiService } from '../../services/api';
import type { NumerologyStory, NumerologyStoryPart } from '../../services/api';
import { stripCitations } from '../../utils/stripCitations';
import { AiText } from '../ui/ai-text';

/** História do mapa: partes salvas no banco, geradas por demanda e reescritas só quando o mapa muda. */
export const useNumerologyStory = () => {
  const [story, setStory] = useState<NumerologyStory | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let alive = true;
    apiService
      .getNumerologyStory()
      .then(saved => alive && setStory(saved))
      .catch(() => undefined); // sem história salva a tela segue só com o botão
    return () => {
      alive = false;
    };
  }, []);

  const generate = useCallback(async () => {
    setLoading(true);
    setFailed(false);
    try {
      setStory(await apiService.generateNumerologyStory());
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  }, []);

  return { story, loading, failed, generate };
};

type StoryState = ReturnType<typeof useNumerologyStory>;

export const StoryControl = ({ story, loading, failed, generate }: StoryState) => {
  const parts = story?.partes ?? [];
  const written = parts.filter(p => p.estado !== 'ausente').length;
  const stale = parts.some(p => p.estado === 'desatualizada');
  const none = written === 0;
  if (story?.completa) return null;

  return (
    <section className="nr-ai" aria-labelledby="nr-story-title">
      <div className="nr-ai-head">
        <span className="nr-ai-badge" aria-hidden="true">✦</span>
        <div>
          <p className="nr-eyebrow">A história do seu mapa</p>
          <h3 id="nr-story-title" className="nr-section-title">
            {none ? 'Peça a leitura da sua história' : stale ? 'Seu mapa mudou desde a última leitura' : 'Falta terminar a sua história'}
          </h3>
        </div>
      </div>
      <p className="nr-text">
        {none
          ? 'Uma numeróloga (IA) conta a história da sua vida em cinco partes, cada uma no ponto certo do relatório: quem você é, o que já viveu, o que vive agora, o que vem pela frente e o fio que liga tudo. Só usa os trechos citados aqui, e cada afirmação traz a fonte.'
          : 'Só as partes novas ou que mudaram serão escritas; as demais ficam como estão.'}
      </p>
      <button type="button" className="nr-btn nr-btn-primary" onClick={generate} disabled={loading} aria-busy={loading}>
        {loading ? 'Escrevendo a história…' : none ? 'Escrever a história do meu mapa' : 'Atualizar a história'}
      </button>
      {failed && (
        <p className="nr-error" role="alert">
          Não foi possível escrever a história agora. Tente novamente.
        </p>
      )}
    </section>
  );
};

export const StoryPart = ({ part }: { part: NumerologyStoryPart }) => {
  if (!part.texto) return null;
  const titleId = `nr-story-${part.id}-title`;
  return (
    <section className="nr-ai" aria-labelledby={titleId}>
      <div className="nr-ai-head">
        <span className="nr-ai-badge" aria-hidden="true">✦</span>
        <div>
          <p className="nr-eyebrow">A história do seu mapa{part.estado === 'desatualizada' ? ' · desatualizada' : ''}</p>
          <h3 id={titleId} className="nr-section-title">{part.titulo}</h3>
        </div>
      </div>
      {part.proposito && (
        <p className="nr-purpose">
          <strong>O que esta parte mostra:</strong> {part.proposito}
        </p>
      )}
      <div className="nr-ai-body">
        <AiText text={stripCitations(part.texto)} />
      </div>
      <p className="nr-cite nr-cite-system">
        Escrita por IA somente a partir dos trechos citados neste relatório; parágrafos sem fonte válida são descartados
        {part.descartados ? ` (${part.descartados} descartado${part.descartados === 1 ? '' : 's'})` : ''}. Se algo parecer fora do que a numerologia
        diz, desconsidere e consulte as seções acima.
      </p>
    </section>
  );
};
