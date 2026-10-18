import React from 'react';
import type { NumerologyGrade, NumerologyGradePinnacle } from '../../services/api';
import losango from '../../content/numerologia/losango.json';
import '../../styles/numerology-report.css';

const chain = (numbers: number[]) => numbers.join(' → ');

/** Losango do mapa: partes da data embaixo, desafios abaixo e as quatro realizações subindo até o topo. */
const Diamond = ({ grade }: { grade: NumerologyGrade }) => {
  const [r1, r2, r3, r4] = grade.realizacoes;
  const [month, day, year] = grade.base;
  const [d1, d2, d3, d4] = grade.desafios;
  const nodes = {
    r4: { x: 160, y: 34 }, r3: { x: 160, y: 104 }, r1: { x: 92, y: 172 }, r2: { x: 228, y: 172 },
    month: { x: 24, y: 240 }, day: { x: 160, y: 240 }, year: { x: 296, y: 240 },
    d1: { x: 92, y: 308 }, d2: { x: 228, y: 308 }, d3: { x: 160, y: 376 }, d4: { x: 160, y: 444 },
  };
  const links: Array<[keyof typeof nodes, keyof typeof nodes]> = [
    ['month', 'r1'], ['day', 'r1'], ['day', 'r2'], ['year', 'r2'], ['r1', 'r3'], ['r2', 'r3'], ['r3', 'r4'],
    ['month', 'r4'], ['year', 'r4'], ['month', 'd1'], ['day', 'd1'], ['day', 'd2'], ['year', 'd2'],
    ['d1', 'd3'], ['d2', 'd3'], ['d3', 'd4'],
  ];
  // as três primeiras terminam em idades fixas; a quarta segue até o fim da vida (o desenho do PDF marca 59, mas o relatório não)
  const label = (p?: NumerologyGradePinnacle, last = false) =>
    p ? (last ? `a partir dos ${p.start_age} anos · ${p.start_year}` : `até ${p.end_age} anos · ${p.end_year}`) : '';
  const draw = (id: keyof typeof nodes, value: number | undefined, kind: 'base' | 'real' | 'desafio') => {
    const { x, y } = nodes[id];
    return (
      <g key={id} className={`nr-dia-node nr-dia-${kind}`}>
        <circle cx={x} cy={y} r={17} />
        <text x={x} y={y + 5} textAnchor="middle" className="nr-dia-num">{value ?? ''}</text>
      </g>
    );
  };
  const summary = grade.realizacoes.map((p, i) => `Realização ${i + 1}: ${p.number}, ${label(p, i === grade.realizacoes.length - 1)}`).join('; ');
  return (
    <svg viewBox="0 8 320 460" className="nr-diamond" role="img" aria-label={`Losango do mapa. ${summary}. Desafios: ${grade.desafios.join(', ')}.`}>
      {links.map(([a, b]) => (
        <line key={`${a}-${b}`} x1={nodes[a].x} y1={nodes[a].y} x2={nodes[b].x} y2={nodes[b].y} className="nr-dia-line" />
      ))}
      {draw('r4', r4?.number, 'real')}
      {draw('r3', r3?.number, 'real')}
      {draw('r1', r1?.number, 'real')}
      {draw('r2', r2?.number, 'real')}
      {draw('month', month, 'base')}
      {draw('day', day, 'base')}
      {draw('year', year, 'base')}
      {draw('d1', d1, 'desafio')}
      {draw('d2', d2, 'desafio')}
      {draw('d3', d3, 'desafio')}
      {draw('d4', d4, 'desafio')}
    </svg>
  );
};

type LosangoFonte = { quem: string; obra: string; pagina: string; citacao: string };

/** Explicação de cada parte do losango: o que é, como se calcula, onde começa e termina, e a fonte (livros citados). */
const DiamondGuide = () => (
  <details className="nr-details nr-losango-guide">
    <summary>{losango.titulo}</summary>
    <p className="nr-text">{losango.intro}</p>
    <p className="nr-cite">{losango.aviso}</p>
    <ol className="nr-losango-list">
      {losango.partes.map(parte => (
        <li key={parte.id} className="nr-losango-item">
          <h5 className="nr-losango-title">{parte.titulo}</h5>
          <p className="nr-losango-where">{parte.onde}</p>
          <dl className="nr-losango-facts">
            <dt>Como se calcula</dt><dd>{parte.calculo}</dd>
            <dt>Começa e termina</dt><dd>{parte.periodo}</dd>
          </dl>
          <ul className="nr-losango-sources">
            {(parte.fontes as LosangoFonte[]).map(f => (
              <li key={`${f.quem}-${f.pagina}`}>
                <q>{f.citacao}</q>
                <span> Fonte: {f.quem}, <em>{f.obra}</em>, {f.pagina}.</span>
              </li>
            ))}
          </ul>
        </li>
      ))}
    </ol>
  </details>
);

/** Idades de cada realização em lista (no celular o desenho é pequeno demais para legendas dentro dele). */
const DiamondAges = ({ grade }: { grade: NumerologyGrade }) => (
  <ol className="nr-ages" aria-label="Idades das realizações">
    {grade.realizacoes.map((p, i) => (
      <li key={i}>
        <span className="nr-ages-n">{p.number}</span>
        <span><strong>{i + 1}ª realização</strong>{' '}
          {i === grade.realizacoes.length - 1
            ? `a partir dos ${p.start_age} anos (${p.start_year}), até o fim da vida`
            : `dos ${p.start_age} aos ${p.end_age} anos (${p.start_year} a ${p.end_year})`}
        </span>
      </li>
    ))}
  </ol>
);

/** Legenda dos círculos do losango: quem lê não precisa adivinhar o que cada traço quer dizer. */
const DiamondKey = () => (
  <ul className="nr-key" aria-label="Legenda do losango">
    <li><span className="nr-key-dot nr-key-real" aria-hidden="true" />Realizações (de cima: a mais tardia)</li>
    <li><span className="nr-key-dot nr-key-base" aria-hidden="true" />Mês, dia e ano do nascimento</li>
    <li><span className="nr-key-dot nr-key-desafio" aria-hidden="true" />Desafios (tracejado)</li>
  </ul>
);

/** Mapa em grade: o mesmo cálculo apresentado como os numerólogos desenham (tabelas e losango). */
export const Grade = ({ grade }: { grade: NumerologyGrade }) => {
  const max = Math.max(1, ...Object.values(grade.ocorrencias));
  const carmic = Object.entries(grade.carmicos);
  return (
    <section id="nr-grade" className="nr-section nr-grade" aria-labelledby="nr-grade-title">
      <header className="nr-section-header">
        <h3 id="nr-grade-title" className="nr-section-title">Seu mapa em grade</h3>
      </header>
      <p className="nr-purpose">
        <strong>O que esta parte mostra:</strong> o mesmo cálculo no formato que os numerólogos desenham: as cadeias de redução,
        os números cármicos, os anos que vêm e o losango das realizações e dos desafios.
      </p>

      <div className="nr-grade-grid">
        <div className="nr-grade-card">
          <h4 className="nr-block-title">Vibrações</h4>
          <table className="nr-table">
            <tbody>
              {grade.vibracoes.map(row => (
                <tr key={row.rotulo}>
                  <th scope="row">{row.rotulo}</th>
                  <td className="nr-chain">{chain(row.cadeia)}</td>
                </tr>
              ))}
              <tr>
                <th scope="row">Números cármicos</th>
                <td>
                  {carmic.length === 0 ? 'Nenhum' : (
                    <div className="nr-pills">
                      {carmic.map(([number, where]) => (
                        <span key={number} className="nr-pill" title={`Aparece em: ${where.join(', ')}`}>{number} · {where.join(', ')}</span>
                      ))}
                    </div>
                  )}
                </td>
              </tr>
              <tr>
                <th scope="row">Lições cármicas</th>
                <td>{grade.licoes_carmicas.length ? grade.licoes_carmicas.join(', ') : 'Nenhuma'}</td>
              </tr>
              <tr>
                <th scope="row">Maturidade</th>
                <td className="nr-chain">{grade.maturidade}</td>
              </tr>
            </tbody>
          </table>
          <ul className="nr-help">
            <li><strong>Alma</strong> é a soma das vogais do nome; <strong>Personalidade</strong>, a das consoantes; <strong>Caminho de Vida</strong>, a da data de nascimento.</li>
            <li>A seta mostra as somas sucessivas, até sobrar um só número (ou um número mestre).</li>
            <li><strong>Números cármicos</strong> são totais 13, 14, 16 ou 19 em algum passo da conta; veja «Dívidas cármicas», logo abaixo.</li>
            <li><strong>Lições cármicas</strong> são os números que faltam no seu nome; veja «Leitura pelo seu nome». <strong>Maturidade</strong> é a soma do Caminho do Destino com a Expressão.</li>
          </ul>
        </div>

        <div className="nr-grade-card">
          <h4 className="nr-block-title">Os próximos anos</h4>
          <table className="nr-table nr-table-years">
            <thead>
              <tr>
                <th scope="col">Ano</th>
                <th scope="col">Idade</th>
                <th scope="col">Ano pessoal</th>
                <th scope="col">Letra</th>
              </tr>
            </thead>
            <tbody>
              {grade.progressao.map(row => {
                const now = row.year === grade.ano_atual ? 'nr-now' : undefined;
                return (
                  <tr key={row.year} className={now}>
                    <th scope="row" className={now}>{row.year}{now && <span className="nr-now-tag"> · este ano</span>}</th>
                    <td className={now}>{row.physical_age}</td>
                    <td className={now}>{row.personal_year}</td>
                    <td className={now}>{row.letter_transit.letter}/{row.letter_transit.number}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <ul className="nr-help">
            <li><strong>Idade</strong> é a que você faz no ano. <strong>Ano pessoal</strong> é o número do seu ano (veja «Como ler»). <strong>Letra</strong> é a letra do nome que rege o ano, com o valor dela (veja «Seus nomes ao longo da vida»).</li>
          </ul>
          <h4 className="nr-block-title nr-grade-sub">Letras do nome por número</h4>
          <ul className="nr-bars" aria-label="Quantas letras do nome valem cada número">
            {Object.entries(grade.ocorrencias).map(([digit, count]) => (
              <li key={digit} className={count === 0 ? 'nr-bar-empty' : undefined}>
                <span className="nr-bar-digit">{digit}</span>
                <span className="nr-bar-track"><span className="nr-bar-fill" style={{ width: `${(count / max) * 100}%` }} /></span>
                <span className="nr-bar-count">{count}</span>
              </li>
            ))}
          </ul>
          <p className="nr-cite">Quanto maior a barra, mais letras do seu nome valem aquele número. Em vermelho, os que não aparecem (as lições cármicas).</p>
        </div>

        <div className="nr-grade-card nr-grade-diamond">
          <h4 className="nr-block-title">Losango do mapa</h4>
          <Diamond grade={grade} />
          <DiamondKey />
          <DiamondAges grade={grade} />
          <DiamondGuide />
          <p className="nr-cite">Em cima, as quatro realizações; no meio, as partes da data de nascimento (mês, dia e ano); embaixo, os desafios.</p>
        </div>
      </div>
    </section>
  );
};
