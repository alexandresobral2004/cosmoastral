import React, { useEffect, useState } from 'react';
import { apiService } from '../../services/api';
import type { NumerologyKarmicDebt, NumerologyKarmicDebts } from '../../services/api';
import { stripCitations } from '../../utils/stripCitations';
import { AiText } from '../ui/ai-text';
import { AI_BODY, BLOCK_TITLE, BTN_PRIMARY, CITE, EYEBROW, ERROR, FONT_SERIF, LEAD, NR_ROOT, SECTION_TITLE, TEXT } from './report-classes';

const DEBT = 'flex flex-col gap-3 rounded-[1.25rem] border border-border bg-card p-[clamp(1rem,3vw,1.5rem)]';
const DEBT_BADGE = `${FONT_SERIF} inline-flex h-12 min-w-[4.25rem] shrink-0 items-center justify-center rounded-xl bg-[linear-gradient(135deg,hsl(var(--primary)),hsl(var(--accent)))] px-3 text-[1.25rem] font-bold text-white`;

const DebtCard = ({ debt, onChange }: { debt: NumerologyKarmicDebt; onChange: (next: NumerologyKarmicDebt) => void }) => {
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const titleId = `nr-debt-${debt.numero}-title`;
  const written = debt.estado !== 'ausente';

  const interpret = async () => {
    setLoading(true);
    setFailed(false);
    try {
      onChange(await apiService.interpretKarmicDebt(debt.numero));
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <article className={DEBT} aria-labelledby={titleId}>
      <header className="flex items-center gap-4">
        <span className={DEBT_BADGE} aria-hidden="true">{debt.fracao}</span>
        <div>
          <h4 id={titleId} className={BLOCK_TITLE}>Dívida cármica {debt.fracao} · {debt.tema}</h4>
          <p className="m-0 max-w-[68ch] text-base leading-[1.75] text-muted-foreground">Aparece no seu mapa em: <strong>{debt.origens.join(', ')}</strong></p>
        </div>
      </header>

      {debt.blocos.map(block => (
        <div key={block.titulo} className="m-0 mb-4 [&_p]:mb-1">
          <h5 className={BLOCK_TITLE}>{block.titulo}</h5>
          <p className={TEXT}>{block.texto}</p>
        </div>
      ))}

      <div className="flex flex-col items-start gap-2 rounded-2xl border border-dashed border-accent/60 bg-accent/5 p-4">
        <h5 className={BLOCK_TITLE}>Interpretação para o seu mapa (IA)</h5>
        {written && debt.texto && (
          <>
            <div className={AI_BODY}><AiText text={stripCitations(debt.texto)} /></div>
            <p className={`${CITE} italic`}>
              Escrita por IA somente a partir de conteúdo verificado; parágrafos sem base válida são descartados
              {debt.descartados ? ` (${debt.descartados} descartado${debt.descartados === 1 ? '' : 's'})` : ''}.
              {debt.estado === 'desatualizada' ? ' O seu mapa mudou desde que ela foi escrita.' : ''}
            </p>
          </>
        )}
        {(!written || debt.estado === 'desatualizada') && (
          <>
            {!written && (
              <p className={TEXT}>
                Uma leitura da {debt.fracao} para o seu mapa, a partir do que a obra diz e do lugar onde ela aparece nos seus números.
                Ela só é escrita quando você pedir.
              </p>
            )}
            <button type="button" className={BTN_PRIMARY} onClick={interpret} disabled={loading} aria-busy={loading}>
              <span aria-hidden="true">✦ </span>
              {loading ? 'Escrevendo…' : written ? `Atualizar a interpretação da ${debt.fracao}` : `Gerar a interpretação da ${debt.fracao}`}
            </button>
          </>
        )}
        {failed && <p className={ERROR} role="alert">Não foi possível escrever a interpretação agora. Tente novamente.</p>}
      </div>
    </article>
  );
};

/** Dívidas cármicas do mapa: texto da obra sempre à vista; a interpretação por IA só quando a pessoa pede. */
export const KarmicDebts = () => {
  const [data, setData] = useState<NumerologyKarmicDebts | null>(null);

  useEffect(() => {
    let alive = true;
    apiService
      .getKarmicDebts()
      .then(result => alive && setData(result))
      .catch(() => undefined); // sem os dados, a seção simplesmente não aparece
    return () => {
      alive = false;
    };
  }, []);

  if (!data || data.dividas.length === 0) return null;
  const replace = (next: NumerologyKarmicDebt) =>
    setData(current => current && { ...current, dividas: current.dividas.map(d => (d.numero === next.numero ? next : d)) });

  return (
    <section className={`${NR_ROOT} gap-6`} aria-labelledby="nr-karma-title">
      <div>
        <p className={EYEBROW}>Dívidas cármicas</p>
        <h3 id="nr-karma-title" className={SECTION_TITLE}>Lições que o seu mapa pede para aprender</h3>
      </div>
      <div className={LEAD}>
        <p className={TEXT}>{data.conceito.texto}</p>
      </div>
      <p className="m-0 rounded-lg border-l-3 border-solid border-l-accent bg-accent/8 px-3.5 py-2.5 text-[0.9375rem] leading-normal text-foreground">
        Em cada dívida, use o botão <strong>✦ Gerar a interpretação</strong> para pedir a leitura personalizada.
      </p>
      {data.dividas.map(debt => (
        <DebtCard key={debt.numero} debt={debt} onChange={replace} />
      ))}
    </section>
  );
};
