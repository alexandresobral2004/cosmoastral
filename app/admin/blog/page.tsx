'use client';

import { useCallback, useEffect, useState } from 'react';
import { API_BASE_URL, AUTH_MODE, HttpClient } from '@/services/api/http-client';
import '@/styles/blog.css';

const http = new HttpClient();

interface Row { id: number; slug: string; kind: string; status: string; title: string; description: string; category: string; created_at: string | null }
interface Detail extends Row {
  summary: string;
  sections: Array<{ titulo: string; paragrafos: string[]; lista?: string[] }>;
  origin: { veiculo: string; titulo: string; url: string } | null;
  review_notes: { jev?: string; inventa?: number; paragrafos_suspeitos?: string[] } | null;
}
interface Run { started_at: string | null; trigger: string; created: number; discarded: Array<{ titulo: string; motivo: string }> }

const STATUS = ['RASCUNHO', 'PUBLICADO', 'DESPUBLICADO'] as const;

export default function AdminBlogPage() {
  const [filter, setFilter] = useState<string>('RASCUNHO');
  const [rows, setRows] = useState<Row[]>([]);
  const [runs, setRuns] = useState<Run[]>([]);
  const [open, setOpen] = useState<Detail | null>(null);
  const [cover, setCover] = useState<string | null>(null);
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const data = await http.request<{ articles: Row[]; runs: Run[] }>(`/api/admin/blog?status_filter=${filter}`);
      setRows(data.articles);
      setRuns(data.runs);
      setMsg('');
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Não foi possível carregar. Entre com uma conta de administrador.');
    }
  }, [filter]);

  useEffect(() => { void load(); }, [load]);

  const loadCover = async (id: number) => {
    setCover(null);
    try {
      const token = http.getAuthToken();
      const res = await fetch(`${API_BASE_URL}/api/admin/blog/${id}/preview-image`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        credentials: AUTH_MODE === 'cookie' ? 'include' : undefined,
      });
      if (res.ok) setCover(URL.createObjectURL(await res.blob()));
    } catch { /* sem capa: o botão de gerar aparece */ }
  };

  const show = async (id: number) => {
    setOpen(await http.request<Detail>(`/api/admin/blog/${id}`));
    void loadCover(id);
  };

  const act = async (path: string, ok: string, after?: () => void) => {
    setBusy(true);
    try {
      await http.request(path, { method: 'POST' }, 240000);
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
    <main className="blog" style={{ maxWidth: 900 }}>
      <h1>Artigos do blog</h1>
      <p className="blog-meta">Os rascunhos são gerados toda segunda-feira. Leia, ajuste a capa se precisar e publique.</p>
      <div role="tablist" style={{ display: 'flex', gap: 8, flexWrap: 'wrap', margin: '12px 0' }}>
        {STATUS.map((s) => (
          <button key={s} role="tab" aria-selected={filter === s} disabled={busy} onClick={() => { setFilter(s); setOpen(null); }}
            style={{ minHeight: 44, padding: '0 14px', borderRadius: 12, border: '1px solid currentColor', fontWeight: filter === s ? 700 : 400 }}>{s.toLowerCase()}</button>
        ))}
        <button disabled={busy} onClick={() => act('/api/admin/blog/run', 'Rodada iniciada. Os rascunhos aparecem em alguns minutos; atualize a página.')}
          style={{ minHeight: 44, padding: '0 14px', borderRadius: 12, background: '#ff8904', color: '#160f24', fontWeight: 700 }}>
          Gerar agora
        </button>
      </div>
      <p className="blog-note">Antes de publicar: as travas automáticas só conferem a forma (tamanho, cópia, números, fatalismo). Compare o texto com a matéria original e leia a nota do Jev; uma interpretação errada ou uma fonte trocada só você percebe.</p>
      {msg && <p className="blog-note" role="status">{msg}</p>}

      {!open && (
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {rows.length === 0 && <li className="blog-note">Nada por aqui.</li>}
          {rows.map((r) => (
            <li key={r.id} className="blog-note">
              <button onClick={() => void show(r.id)} style={{ textAlign: 'left', width: '100%', minHeight: 44 }}>
                <strong>{r.title}</strong><br /><span className="blog-meta">{r.category} · {r.kind.toLowerCase()}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {open && (
        <article>
          <button onClick={() => setOpen(null)} style={{ minHeight: 44 }}>← Voltar à lista</button>
          <h2>{open.title}</h2>
          <p className="blog-meta">{open.category} · {open.kind.toLowerCase()} · {open.status.toLowerCase()}</p>
          {cover ? <img className="blog-cover" src={cover} alt="Capa" /> : <p className="blog-note">Sem capa. Gere uma antes de publicar.</p>}
          {open.review_notes && (
            <p className="blog-note">
              Conferência do Jev: {open.review_notes.jev}
              {open.review_notes.inventa ? ` · ${open.review_notes.inventa} parágrafo(s) suspeito(s):` : ''}
              {(open.review_notes.paragrafos_suspeitos ?? []).map((p) => <em key={p} style={{ display: 'block' }}>«{p}…»</em>)}
            </p>
          )}
          {open.origin && <p className="blog-note">Matéria original ({open.origin.veiculo}): <a href={open.origin.url} target="_blank" rel="noopener noreferrer">{open.origin.titulo}</a></p>}
          <p className="blog-summary">{open.summary}</p>
          {open.sections.map((s) => (
            <section key={s.titulo}>
              <h3>{s.titulo}</h3>
              {s.paragrafos.map((p, i) => <p key={i}>{p}</p>)}
              {s.lista?.length ? <ul>{s.lista.map((li, i) => <li key={i}>{li}</li>)}</ul> : null}
            </section>
          ))}
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', margin: '16px 0' }}>
            {open.status !== 'PUBLICADO' && (
              <button disabled={busy} onClick={() => act(`/api/admin/blog/${open.id}/publish`, 'Publicado.', () => setOpen(null))}
                style={{ minHeight: 44, padding: '0 16px', borderRadius: 12, background: '#ff8904', color: '#160f24', fontWeight: 700 }}>Publicar</button>
            )}
            {open.status === 'PUBLICADO' && (
              <button disabled={busy} onClick={() => act(`/api/admin/blog/${open.id}/unpublish`, 'Despublicado.', () => setOpen(null))} style={{ minHeight: 44 }}>Despublicar</button>
            )}
            <button disabled={busy} onClick={() => act(`/api/admin/blog/${open.id}/regenerate-image`, 'Nova capa gerada.', () => void loadCover(open.id))} style={{ minHeight: 44 }}>Gerar outra capa</button>
            <button disabled={busy} onClick={() => act(`/api/admin/blog/${open.id}/reject`, 'Rejeitado.', () => setOpen(null))} style={{ minHeight: 44 }}>Rejeitar</button>
          </div>
        </article>
      )}

      <section>
        <h2>Últimas rodadas</h2>
        {runs.map((r) => (
          <details key={r.started_at ?? Math.random()} className="blog-note">
            <summary>{r.started_at?.slice(0, 16).replace('T', ' ')} · {r.trigger} · {r.created} criado(s) · {r.discarded.length} descartado(s)</summary>
            <ul>{r.discarded.map((d, i) => <li key={i}><strong>{d.titulo}</strong>: {d.motivo}</li>)}</ul>
          </details>
        ))}
      </section>
    </main>
  );
}
