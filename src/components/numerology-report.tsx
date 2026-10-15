import React, { useState } from 'react';
import { apiService } from '../services/api';
import type { NumerologyAiInterpretation, NumerologyReport, NumerologyReportBlock, NumerologyReportItem } from '../services/api';
import { AstroCard } from './astro-card';
import { AstroButton } from './astro-button';
import { AiText } from './ui/ai-text';
import '../styles/numerology-report.css';

const Source = ({ fonte }: { fonte: NonNullable<NumerologyReportBlock['fonte']> }) => (
  <p className="numreport-source">
    Fonte: {fonte.autor}, <em>{fonte.obra}</em>, {fonte.paginas}
  </p>
);

const SYSTEM_TYPES = new Set(['sistema', 'pergunta']);

const Block = ({ block }: { block: NumerologyReportBlock }) => {
  const lines = block.texto.split('\n').filter(line => line.trim());
  return (
    <div className={`numreport-block numreport-block-${block.tipo}`}>
      <h5 className="numreport-block-title">
        <span className="numreport-marker" aria-hidden="true" />
        {block.titulo}
      </h5>
      {block.tipo === 'pergunta' ? (
        <ul className="numreport-questions">
          {lines.map(line => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      ) : (
        lines.map(line => (
          <p key={line} className="numreport-text">
            {line}
          </p>
        ))
      )}
      {block.fonte ? (
        <Source fonte={block.fonte} />
      ) : (
        SYSTEM_TYPES.has(block.tipo) && (
          <p className="numreport-source">Texto do sistema, montado a partir dos números do seu mapa e das palavras da obra.</p>
        )
      )}
    </div>
  );
};

const Item = ({ item }: { item: NumerologyReportItem }) => (
  <article className="numreport-item">
    <h4 className="numreport-item-title">
      {item.numero !== null && <span className="numreport-number">{item.numero}</span>}
      {item.rotulo}
    </h4>
    {item.blocos.map((block, i) => (
      <Block key={`${block.tipo}-${i}`} block={block} />
    ))}
  </article>
);

const AiInterpretation = () => {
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
    <AstroCard>
      <h3 className="numreport-section-title numreport-section-resumo">Interpretação da numeróloga (IA)</h3>
      {!result ? (
        <>
          <p className="numreport-text">
            Uma leitura integrada e em linguagem corrida, escrita por IA atuando como numeróloga pitagórica. Ela só pode usar
            os trechos citados neste relatório, e cada afirmação traz a fonte entre parênteses.
          </p>
          <AstroButton onClick={generate} disabled={loading}>
            {loading ? 'Escrevendo a interpretação…' : 'Pedir a interpretação'}
          </AstroButton>
          {failed && <p className="numreport-error">Não foi possível gerar a interpretação agora. Tente novamente.</p>}
        </>
      ) : (
        <>
          <AiText text={result.interpretacao} />
          <p className="numreport-source">
            Escrita por IA somente a partir dos trechos citados neste relatório; parágrafos sem fonte válida são descartados
            ({result.descartados} descartado{result.descartados === 1 ? '' : 's'}). Se algo parecer fora do que a numerologia
            diz, desconsidere e consulte as seções acima.
          </p>
        </>
      )}
    </AstroCard>
  );
};

export const NumerologyReportView = () => {
  const [report, setReport] = useState<NumerologyReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);

  const load = async () => {
    setLoading(true);
    setFailed(false);
    try {
      setReport(await apiService.getNumerologyReport());
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  };

  if (!report) {
    return (
      <AstroCard>
        <h2 className="numreport-title">Relatório detalhado: passado, presente e futuro</h2>
        <p className="numreport-text">
          Leitura completa do seu mapa pela numerologia pitagórica, com o que está nas entrelinhas de cada
          vibração, cada trecho com a obra e a página de origem.
        </p>
        <AstroButton onClick={load} disabled={loading}>
          {loading ? 'Montando relatório…' : 'Ver relatório detalhado'}
        </AstroButton>
        {failed && <p className="numreport-error">Não foi possível montar o relatório agora. Tente novamente.</p>}
      </AstroCard>
    );
  }

  return (
    <div className="numreport">
      <AstroCard>
        <h2 className="numreport-title">Relatório detalhado de {report.nome}</h2>
        <p className="numreport-text">{report.aviso}</p>
        <p className="numreport-method">{report.metodo}</p>
        <p className="numreport-method">
          Este relatório segue o método da ABRAN e pode diferir do mapa rápido mostrado acima, que usa um cálculo simplificado.
        </p>
        {report.nota_metodo && (
          <div className="numreport-intro">
            <h5 className="numreport-block-title">
              <span className="numreport-marker" aria-hidden="true" />
              Por que a tabela pitagórica
            </h5>
            <p className="numreport-text">{report.nota_metodo.texto}</p>
            <Source fonte={report.nota_metodo.fonte} />
          </div>
        )}
      </AstroCard>
      {report.secoes.map(section => (
        <AstroCard key={section.id}>
          <h3 className={`numreport-section-title numreport-section-${section.id}`}>{section.titulo}</h3>
          {section.introducao && (
            <div className="numreport-intro">
              <p className="numreport-text">{section.introducao.texto}</p>
              {section.introducao.fonte && <Source fonte={section.introducao.fonte} />}
            </div>
          )}
          {section.itens.length === 0 && <p className="numreport-text">Nenhum período nesta fase.</p>}
          {section.itens.map(item => (
            <Item key={item.rotulo} item={item} />
          ))}
        </AstroCard>
      ))}
      <AiInterpretation />
      <p className="numreport-source numreport-footer">{report.fonte.natureza}</p>
    </div>
  );
};
