import React, { useCallback, useEffect, useState } from 'react';
import { apiService } from '../../services/api';
import type { NumerologyStory, NumerologyStoryPart } from '../../services/api';
import { stripCitations } from '../../utils/stripCitations';
import { AiText } from '../ui/ai-text';
import { AI, AI_BADGE, AI_BODY, AI_EYEBROW, AI_HEAD, BTN_PRIMARY, CITE, ERROR, PURPOSE, SECTION_TITLE, TEXT } from './report-classes';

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
    <section className={AI} aria-labelledby="nr-story-title">
      <div className={AI_HEAD}>
        <span className={AI_BADGE} aria-hidden="true">✦</span>
        <div>
          <p className={AI_EYEBROW}>A história do seu mapa</p>
          <h3 id="nr-story-title" className={SECTION_TITLE}>
            {none ? 'Peça a leitura da sua história' : stale ? 'Seu mapa mudou desde a última leitura' : 'Falta terminar a sua história'}
          </h3>
        </div>
      </div>
      <p className={TEXT}>
        {none
          ? 'Uma numeróloga (IA) conta a história da sua vida em cinco partes, cada uma no ponto certo do relatório: quem você é, o que já viveu, o que vive agora, o que vem pela frente e o fio que liga tudo. Só usa os trechos citados aqui, e cada afirmação traz a fonte.'
          : 'Só as partes novas ou que mudaram serão escritas; as demais ficam como estão.'}
      </p>
      <button type="button" className={BTN_PRIMARY} onClick={generate} disabled={loading} aria-busy={loading}>
        {loading ? 'Escrevendo a história…' : none ? 'Escrever a história do meu mapa' : 'Atualizar a história'}
      </button>
      {failed && (
        <p className={ERROR} role="alert">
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
    <section className={AI} aria-labelledby={titleId}>
      <div className={AI_HEAD}>
        <span className={AI_BADGE} aria-hidden="true">✦</span>
        <div>
          <p className={AI_EYEBROW}>A história do seu mapa{part.estado === 'desatualizada' ? ' · desatualizada' : ''}</p>
          <h3 id={titleId} className={SECTION_TITLE}>{part.titulo}</h3>
        </div>
      </div>
      {part.proposito && (
        <p className={PURPOSE}>
          <strong>O que esta parte mostra:</strong> {part.proposito}
        </p>
      )}
      <div className={AI_BODY}>
        <AiText text={stripCitations(part.texto)} />
      </div>
      <p className={`${CITE} italic`}>
        Escrita por IA somente a partir dos trechos citados neste relatório; parágrafos sem fonte válida são descartados
        {part.descartados ? ` (${part.descartados} descartado${part.descartados === 1 ? '' : 's'})` : ''}. Se algo parecer fora do que a numerologia
        diz, desconsidere e consulte as seções acima.
      </p>
    </section>
  );
};
