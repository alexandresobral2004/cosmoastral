import React, { useEffect, useState } from 'react';
import { apiService } from '../../services/api';
import type { NumerologyKarmicDebt, NumerologyKarmicDebts } from '../../services/api';
import { AiText } from '../ui/ai-text';
import { shortCite } from './report-meta';
import '../../styles/numerology-report.css';

const Cite = ({ fonte }: { fonte: { autor: string; paginas: string } }) => <p className="nr-cite">{shortCite(fonte)}</p>;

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
    <article className="nr-debt" aria-labelledby={titleId}>
      <header className="nr-debt-head">
        <span className="nr-debt-badge" aria-hidden="true">{debt.fracao}</span>
        <div>
          <h4 id={titleId} className="nr-block-title">Dívida cármica {debt.fracao} · {debt.tema}</h4>
          <p className="nr-text nr-debt-where">Aparece no seu mapa em: <strong>{debt.origens.join(', ')}</strong></p>
        </div>
      </header>

      {debt.blocos.map(block => (
        <div key={block.titulo} className="nr-debt-block">
          <h5 className="nr-block-title">{block.titulo}</h5>
          <p className="nr-text">{block.texto}</p>
          <Cite fonte={block.fonte} />
        </div>
      ))}

      <div className="nr-debt-ai">
        <h5 className="nr-block-title">Interpretação para o seu mapa (IA)</h5>
        {written && debt.texto && (
          <>
            <div className="nr-ai-body"><AiText text={debt.texto} /></div>
            <p className="nr-cite nr-cite-system">
              Escrita por IA somente a partir dos trechos citados; parágrafos sem fonte válida são descartados
              {debt.descartados ? ` (${debt.descartados} descartado${debt.descartados === 1 ? '' : 's'})` : ''}.
              {debt.estado === 'desatualizada' ? ' O seu mapa mudou desde que ela foi escrita.' : ''}
            </p>
          </>
        )}
        {(!written || debt.estado === 'desatualizada') && (
          <>
            {!written && (
              <p className="nr-text">
                Uma leitura da {debt.fracao} para o seu mapa, a partir do que a obra diz e do lugar onde ela aparece nos seus números.
                Ela só é escrita quando você pedir.
              </p>
            )}
            <button type="button" className="nr-btn nr-btn-primary" onClick={interpret} disabled={loading} aria-busy={loading}>
              <span aria-hidden="true">✦ </span>
              {loading ? 'Escrevendo…' : written ? `Atualizar a interpretação da ${debt.fracao}` : `Gerar a interpretação da ${debt.fracao}`}
            </button>
          </>
        )}
        {failed && <p className="nr-error" role="alert">Não foi possível escrever a interpretação agora. Tente novamente.</p>}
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
    <section className="nr nr-karma" aria-labelledby="nr-karma-title">
      <div>
        <p className="nr-eyebrow">Dívidas cármicas</p>
        <h3 id="nr-karma-title" className="nr-section-title">Lições que o seu mapa pede para aprender</h3>
      </div>
      <div className="nr-lead">
        <p className="nr-text">{data.conceito.texto}</p>
        <Cite fonte={data.conceito.fonte} />
      </div>
      <p className="nr-hint">Em cada dívida, use o botão <strong>✦ Gerar a interpretação</strong> para pedir a leitura personalizada.</p>
      {data.dividas.map(debt => (
        <DebtCard key={debt.numero} debt={debt} onChange={replace} />
      ))}
    </section>
  );
};
