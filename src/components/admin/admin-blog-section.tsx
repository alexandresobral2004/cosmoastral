'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiService } from '@/services/api';
import type { AdminArticleDetail, AdminArticleRow, AdminBlogRun } from '@/services/api/admin-api';
import '@/styles/admin.css';

const STATUS = ['RASCUNHO', 'PUBLICADO', 'DESPUBLICADO'] as const;

export const AdminBlogSection = () => {
  const [filter, setFilter] = useState<string>('RASCUNHO');
  const [rows, setRows] = useState<AdminArticleRow[]>([]);
  const [runs, setRuns] = useState<AdminBlogRun[]>([]);
  const [open, setOpen] = useState<AdminArticleDetail | null>(null);
  const [cover, setCover] = useState<string | null>(null);
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const data = await apiService.listAdminArticles(filter);
      setRows(data.articles);
      setRuns(data.runs);
      setMsg('');
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Não foi possível carregar os artigos.');
    }
  }, [filter]);

  useEffect(() => { void load(); }, [load]);

  const loadCover = async (id: number) => {
    setCover(null);
    try { setCover(await apiService.getAdminCoverUrl(id)); } catch { /* sem capa: o botão de gerar aparece */ }
  };

  const show = async (id: number) => {
    try {
      setOpen(await apiService.getAdminArticle(id));
      void loadCover(id);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Não foi possível abrir o artigo.');
    }
  };

  const act = async (path: string, ok: string, after?: () => void) => {
    setBusy(true);
    try {
      await apiService.adminBlogAction(path);
      setMsg(ok);
      after?.();
      await load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Falhou.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="adm" aria-labelledby="adm-blog-title">
      <header className="adm-head">
        <div>
          <h1 id="adm-blog-title" className="adm-title">Artigos do blog</h1>
          <p className="adm-sub">O robô gera os rascunhos toda segunda-feira. Leia, ajuste a capa se precisar e publique.</p>
        </div>
        <button className="adm-btn adm-btn-primary" disabled={busy}
          onClick={() => act('/run', 'Rodada iniciada. Os rascunhos aparecem em alguns minutos; atualize a lista.')}>
          Gerar agora
        </button>
      </header>

      <div role="tablist" className="adm-tabs">
        {STATUS.map((s) => (
          <button key={s} role="tab" aria-selected={filter === s} className="adm-tab" disabled={busy}
            onClick={() => { setFilter(s); setOpen(null); }}>{s.toLowerCase()}</button>
        ))}
        <button className="adm-btn" disabled={busy} onClick={() => void load()}>Atualizar</button>
      </div>

      <p className="adm-note">Antes de publicar: as travas automáticas só conferem a forma (tamanho, cópia, números, fatalismo). Compare o texto com a matéria original e leia a nota do Jev; uma interpretação errada ou uma fonte trocada só você percebe.</p>
      {msg && <p className="adm-note adm-note-status" role="status">{msg}</p>}

      {!open && (
        <ul className="adm-list">
          {rows.length === 0 && <li className="adm-empty">Nada por aqui.</li>}
          {rows.map((r) => (
            <li key={r.id}>
              <button className="adm-item" onClick={() => void show(r.id)}>
                <strong>{r.title}</strong>
                <span className="adm-meta">{r.category} · {r.kind.toLowerCase()}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {open && (
        <article className="adm-article">
          <button className="adm-btn" onClick={() => setOpen(null)}>← Voltar à lista</button>
          <h2>{open.title}</h2>
          <p className="adm-meta">{open.category} · {open.kind.toLowerCase()} · {open.status.toLowerCase()}</p>
          {cover ? <img className="adm-cover" src={cover} alt="Capa" /> : <p className="adm-note">Sem capa. Gere uma antes de publicar.</p>}
          {open.review_notes && (
            <p className="adm-note">
              Conferência do Jev: {open.review_notes.jev}
              {open.review_notes.inventa ? ` · ${open.review_notes.inventa} parágrafo(s) suspeito(s):` : ''}
              {(open.review_notes.paragrafos_suspeitos ?? []).map((p) => <em key={p} className="adm-block">«{p}…»</em>)}
            </p>
          )}
          {open.origin && (
            <p className="adm-note">Matéria original ({open.origin.veiculo}): <a href={open.origin.url} target="_blank" rel="noopener noreferrer">{open.origin.titulo}</a></p>
          )}
          <p className="adm-lead">{open.summary}</p>
          {open.sections.map((s) => (
            <div key={s.titulo}>
              <h3>{s.titulo}</h3>
              {s.paragrafos.map((p, i) => <p key={i}>{p}</p>)}
              {s.lista?.length ? <ul>{s.lista.map((li, i) => <li key={i}>{li}</li>)}</ul> : null}
            </div>
          ))}
          <div className="adm-actions">
            {open.status !== 'PUBLICADO' && (
              <button className="adm-btn adm-btn-primary" disabled={busy}
                onClick={() => act(`/${open.id}/publish`, 'Publicado.', () => setOpen(null))}>Publicar</button>
            )}
            {open.status === 'PUBLICADO' && (
              <button className="adm-btn" disabled={busy}
                onClick={() => act(`/${open.id}/unpublish`, 'Despublicado.', () => setOpen(null))}>Despublicar</button>
            )}
            <button className="adm-btn" disabled={busy}
              onClick={() => act(`/${open.id}/regenerate-image`, 'Nova capa gerada.', () => void loadCover(open.id))}>Gerar outra capa</button>
            <button className="adm-btn adm-btn-danger" disabled={busy}
              onClick={() => act(`/${open.id}/reject`, 'Rejeitado.', () => setOpen(null))}>Rejeitar</button>
          </div>
        </article>
      )}

      <h2 className="adm-h2">Últimas rodadas</h2>
      {runs.length === 0 && <p className="adm-empty">Nenhuma rodada ainda.</p>}
      {runs.map((r, i) => (
        <details key={`${r.started_at}-${i}`} className="adm-note">
          <summary>{r.started_at?.slice(0, 16).replace('T', ' ')} · {r.trigger} · {r.created} criado(s) · {r.discarded.length} descartado(s)</summary>
          <ul>{r.discarded.map((d, j) => <li key={j}><strong>{d.titulo}</strong>: {d.motivo}</li>)}</ul>
        </details>
      ))}
    </section>
  );
};
