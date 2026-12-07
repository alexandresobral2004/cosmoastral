import React from 'react';
import type { NumerologyGrade, NumerologyGradePinnacle } from '../../services/api';
import losango from '../../content/numerologia/losango.json';
import { BLOCK_TITLE, CITE, DETAILS, FONT_SERIF, PURPOSE, SECTION, SECTION_HEADER, SECTION_TITLE, TEXT } from './report-classes';

const chain = (numbers: number[]) => numbers.join(' → ');

const DANGER = 'text-[hsl(var(--destructive,var(--accent)))]';
/* Cada tipo de círculo do losango define o seu conjunto de traços (não se somam, para não brigar entre si). */
const DOT_BASE = '[&_circle]:fill-card [&_circle]:stroke-muted-foreground [&_circle]:[stroke-width:1.5]';
const DOT_REAL = '[&_circle]:fill-card [&_circle]:stroke-accent [&_circle]:[stroke-width:2.5]';
const DOT_DESAFIO = '[&_circle]:fill-card [&_circle]:stroke-primary [&_circle]:[stroke-dasharray:3_3] [&_circle]:[stroke-width:1.5]';
const DOT_CLASS = { base: DOT_BASE, real: DOT_REAL, desafio: DOT_DESAFIO };

const TABLE =
  'w-full border-collapse text-[0.9375rem] [&_td]:border-b [&_td]:border-border [&_td]:px-2.5 [&_td]:py-2 [&_td]:text-left [&_td]:align-top [&_th]:border-b [&_th]:border-border [&_th]:px-2.5 [&_th]:py-2 [&_th]:text-left [&_th]:align-top [&_th]:whitespace-nowrap [&_th]:font-semibold [&_th]:text-foreground [&_tbody_tr:last-child_td]:border-b-0 [&_tbody_tr:last-child_th]:border-b-0';
/* Celular: linhas empilhadas (rótulo em cima, valor embaixo). A tabela dos anos não empilha. */
const TABLE_STACK =
  'max-[520px]:[&_tr]:block max-[520px]:[&_tr]:border-b max-[520px]:[&_tr]:border-border max-[520px]:[&_tr]:py-2 max-[520px]:[&_tbody_tr:last-child]:border-b-0 max-[520px]:[&_th]:block max-[520px]:[&_th]:whitespace-normal max-[520px]:[&_th]:border-b-0 max-[520px]:[&_th]:py-0.5 max-[520px]:[&_th]:text-[0.8125rem] max-[520px]:[&_th]:font-semibold max-[520px]:[&_th]:text-muted-foreground max-[520px]:[&_td]:block max-[520px]:[&_td]:whitespace-normal max-[520px]:[&_td]:border-b-0 max-[520px]:[&_td]:py-0.5 max-[520px]:[&_td]:text-base';
const TABLE_YEARS =
  'max-[520px]:[&_td]:px-1.5 max-[520px]:[&_th]:px-1.5 [&_td]:text-center [&_td]:tabular-nums [&_th]:px-2.5 [&_th]:py-2 [&_thead_th]:text-[0.8125rem] [&_thead_th]:text-muted-foreground';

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
      <g key={id} className={DOT_CLASS[kind]}>
        <circle cx={x} cy={y} r={17} />
        <text x={x} y={y + 5} textAnchor="middle" className="fill-foreground text-[18px] font-bold">{value ?? ''}</text>
      </g>
    );
  };
  const summary = grade.realizacoes.map((p, i) => `Realização ${i + 1}: ${p.number}, ${label(p, i === grade.realizacoes.length - 1)}`).join('; ');
  return (
    <svg viewBox="0 8 320 460" className="h-auto w-full max-w-[22rem]" role="img" aria-label={`Losango do mapa. ${summary}. Desafios: ${grade.desafios.join(', ')}.`}>
      {links.map(([a, b]) => (
        <line key={`${a}-${b}`} x1={nodes[a].x} y1={nodes[a].y} x2={nodes[b].x} y2={nodes[b].y} className="stroke-border [stroke-width:1.5]" />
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

/** Explicação de cada parte do losango: o que é, como se calcula, onde começa e termina. */
const DiamondGuide = () => (
  <details className={DETAILS}>
    <summary>{losango.titulo}</summary>
    <p className={TEXT}>{losango.intro}</p>
    <p className={CITE}>{losango.aviso}</p>
    <ol className="m-0 mt-3 grid list-none grid-cols-[repeat(auto-fit,minmax(min(100%,19rem),1fr))] gap-3 p-0">
      {losango.partes.map(parte => (
        <li
          key={parte.id}
          className="flex flex-col gap-1.5 rounded-[0.875rem] border border-border bg-background px-4 py-3.5 max-[520px]:px-3.5 max-[520px]:py-3"
        >
          <h5 className="m-0 text-base font-bold text-foreground">{parte.titulo}</h5>
          <p className="m-0 text-[0.8125rem] text-muted-foreground">{parte.onde}</p>
          <dl className="m-0 grid gap-0.5 text-[0.9375rem] leading-normal [&_dd]:m-0 [&_dd]:text-foreground [&_dt]:mt-1.5 [&_dt]:text-[0.75rem] [&_dt]:font-bold [&_dt]:uppercase [&_dt]:tracking-[0.06em] [&_dt]:text-accent">
            <dt>Como se calcula</dt><dd>{parte.calculo}</dd>
            <dt>Começa e termina</dt><dd>{parte.periodo}</dd>
          </dl>
        </li>
      ))}
    </ol>
  </details>
);

/** Idades de cada realização em lista (no celular o desenho é pequeno demais para legendas dentro dele). */
const DiamondAges = ({ grade }: { grade: NumerologyGrade }) => (
  <ol className="m-0 flex w-full max-w-[34rem] list-none flex-col gap-2 p-0" aria-label="Idades das realizações">
    {grade.realizacoes.map((p, i) => (
      <li key={i} className="flex items-center gap-3 rounded-xl border border-border px-3 py-2.5 text-[0.9375rem] leading-[1.4] text-foreground">
        <span className={`${FONT_SERIF} inline-flex h-9 w-9 flex-none items-center justify-center rounded-full border-[2.5px] border-accent bg-card font-bold`}>
          {p.number}
        </span>
        <span><strong>{i + 1}ª realização</strong>{' '}
          {i === grade.realizacoes.length - 1
            ? `a partir dos ${p.start_age} anos (${p.start_year}), até o fim da vida`
            : `dos ${p.start_age} aos ${p.end_age} anos (${p.start_year} a ${p.end_year})`}
        </span>
      </li>
    ))}
  </ol>
);

const DOT = 'inline-block h-4 w-4 rounded-full bg-card';
/** Legenda dos círculos do losango: quem lê não precisa adivinhar o que cada traço quer dizer. */
const DiamondKey = () => (
  <ul
    className="m-0 flex list-none flex-wrap justify-center gap-x-5 gap-y-1.5 p-0 text-sm text-muted-foreground max-[520px]:flex-col max-[520px]:items-start"
    aria-label="Legenda do losango"
  >
    <li className="inline-flex items-center gap-2"><span className={`${DOT} border-[2.5px] border-accent`} aria-hidden="true" />Realizações (de cima: a mais tardia)</li>
    <li className="inline-flex items-center gap-2"><span className={`${DOT} border-[1.5px] border-muted-foreground`} aria-hidden="true" />Mês, dia e ano do nascimento</li>
    <li className="inline-flex items-center gap-2"><span className={`${DOT} border-[1.5px] border-dashed border-primary`} aria-hidden="true" />Desafios (tracejado)</li>
  </ul>
);

/** Mapa em grade: o mesmo cálculo apresentado como os numerólogos desenham (tabelas e losango). */
export const Grade = ({ grade }: { grade: NumerologyGrade }) => {
  const max = Math.max(1, ...Object.values(grade.ocorrencias));
  const carmic = Object.entries(grade.carmicos);
  const CARD = 'flex min-w-0 flex-col gap-3 overflow-x-auto rounded-[1.25rem] border border-border bg-card p-5 max-[520px]:rounded-2xl max-[520px]:p-4';
  const HELP = 'm-0 flex list-none flex-col gap-1.5 pl-[1.1rem] text-sm leading-[1.55] text-muted-foreground [&_strong]:text-foreground';
  return (
    <section id="nr-grade" className={SECTION} aria-labelledby="nr-grade-title">
      <header className={SECTION_HEADER}>
        <h3 id="nr-grade-title" className={SECTION_TITLE}>Seu mapa em grade</h3>
      </header>
      <p className={PURPOSE}>
        <strong>O que esta parte mostra:</strong> o mesmo cálculo no formato que os numerólogos desenham: as cadeias de redução,
        os números cármicos, os anos que vêm e o losango das realizações e dos desafios.
      </p>

      <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,24rem),1fr))] items-start gap-4">
        <div className={CARD}>
          <h4 className={BLOCK_TITLE}>Vibrações</h4>
          <table className={`${TABLE} ${TABLE_STACK}`}>
            <tbody>
              {grade.vibracoes.map(row => (
                <tr key={row.rotulo}>
                  <th scope="row">{row.rotulo}</th>
                  <td className="font-semibold text-foreground [overflow-wrap:anywhere] tabular-nums">{chain(row.cadeia)}</td>
                </tr>
              ))}
              <tr>
                <th scope="row">Números cármicos</th>
                <td className="text-muted-foreground">
                  {carmic.length === 0 ? 'Nenhum' : (
                    <div className="flex flex-wrap gap-1.5">
                      {carmic.map(([number, where]) => (
                        <span
                          key={number}
                          className="inline-block whitespace-nowrap rounded-full border border-accent/50 bg-accent/15 px-2.5 py-0.5 text-[0.8125rem] font-semibold text-foreground"
                          title={`Aparece em: ${where.join(', ')}`}
                        >
                          {number} · {where.join(', ')}
                        </span>
                      ))}
                    </div>
                  )}
                </td>
              </tr>
              <tr>
                <th scope="row">Lições cármicas</th>
                <td className="text-muted-foreground">{grade.licoes_carmicas.length ? grade.licoes_carmicas.join(', ') : 'Nenhuma'}</td>
              </tr>
              <tr>
                <th scope="row">Maturidade</th>
                <td className="font-semibold text-foreground [overflow-wrap:anywhere] tabular-nums">{grade.maturidade}</td>
              </tr>
            </tbody>
          </table>
          <ul className={HELP}>
            <li><strong>Alma</strong> é a soma das vogais do nome; <strong>Personalidade</strong>, a das consoantes; <strong>Caminho de Vida</strong>, a da data de nascimento.</li>
            <li>A seta mostra as somas sucessivas, até sobrar um só número.</li>
            <li><strong>Números cármicos</strong> são totais 13, 14, 16 ou 19 em algum passo da conta; veja «Dívidas cármicas», logo abaixo.</li>
            <li><strong>Lições cármicas</strong> são os números que faltam no seu nome; veja «Leitura pelo seu nome». <strong>Maturidade</strong> é a soma do Caminho do Destino com a Expressão.</li>
          </ul>
        </div>

        <div className={CARD}>
          <h4 className={BLOCK_TITLE}>Os próximos anos</h4>
          <table className={`${TABLE} ${TABLE_YEARS}`}>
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
                const now = row.year === grade.ano_atual;
                const cell = now ? 'bg-accent/15 font-bold text-foreground' : 'text-muted-foreground';
                return (
                  <tr key={row.year} data-now={now || undefined}>
                    <th scope="row" className={now ? 'bg-accent/15 font-bold text-foreground' : undefined}>
                      {row.year}
                      {now && <span className="text-[0.8125rem] font-semibold text-accent"> · este ano</span>}
                    </th>
                    <td className={cell}>{row.physical_age}</td>
                    <td className={cell}>{row.personal_year}</td>
                    <td className={cell}>{row.letter_transit.letter}/{row.letter_transit.number}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <ul className={HELP}>
            <li><strong>Idade</strong> é a que você faz no ano. <strong>Ano pessoal</strong> é o número do seu ano (veja «Como ler»). <strong>Letra</strong> é a letra do nome que rege o ano, com o valor dela (veja «Seus nomes ao longo da vida»).</li>
          </ul>
          <h4 className={`${BLOCK_TITLE} mt-2`}>Letras do nome por número</h4>
          <ul className="m-0 flex list-none flex-col gap-1.5 p-0" aria-label="Quantas letras do nome valem cada número">
            {Object.entries(grade.ocorrencias).map(([digit, count]) => (
              <li key={digit} className="grid grid-cols-[1.25rem_1fr_1.75rem] items-center gap-2 text-sm">
                <span className={`font-bold ${count === 0 ? DANGER : 'text-foreground'}`}>{digit}</span>
                <span className="h-2.5 overflow-hidden rounded-full bg-muted/60">
                  <span
                    className={`block h-full rounded-full bg-[linear-gradient(90deg,hsl(var(--primary)),hsl(var(--accent)))] ${count > 0 ? 'min-w-[2px]' : ''}`}
                    style={{ width: `${(count / max) * 100}%` }}
                  />
                </span>
                <span className={`text-right tabular-nums ${count === 0 ? DANGER : 'text-muted-foreground'}`}>{count}</span>
              </li>
            ))}
          </ul>
          <p className={CITE}>Quanto maior a barra, mais letras do seu nome valem aquele número. Em vermelho, os que não aparecem (as lições cármicas).</p>
        </div>

        <div className={`${CARD} col-span-full items-center`}>
          <h4 className={BLOCK_TITLE}>Losango do mapa</h4>
          <Diamond grade={grade} />
          <DiamondKey />
          <DiamondAges grade={grade} />
          <DiamondGuide />
          <p className={CITE}>Em cima, as quatro realizações; no meio, as partes da data de nascimento (mês, dia e ano); embaixo, os desafios.</p>
        </div>
      </div>
    </section>
  );
};
