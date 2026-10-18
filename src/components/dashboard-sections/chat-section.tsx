import React, { useCallback, useEffect, useRef, useState } from 'react';
import { UIIcons } from '../ui-icons';
import { apiService } from '../../services/api';
import type { ChatLimits, ChatMessage } from '../../services/api';
import '../../styles/chat-section.css';

const SUGGESTIONS = [
  'Quais são os meus pontos fortes?',
  'O que o meu Caminho do Destino quer dizer?',
  'Como está o meu ano pessoal?',
  'O que o meu Ascendente mostra de mim?',
];

const MAX_LENGTH = 500;

/** Troca [F1] por um selo discreto; o texto continua puro (sem HTML vindo da IA). */
const withRefs = (text: string) =>
  text.split(/(\[F\d+\])/g).map((part, i) =>
    /^\[F\d+\]$/.test(part) ? <sup key={i} className="chat-ref">{part.slice(1, -1)}</sup> : <React.Fragment key={i}>{part}</React.Fragment>);

const Bubble = ({ message }: { message: ChatMessage }) => (
  <li className={`chat-row chat-row-${message.role}`}>
    <div className={`chat-bubble chat-bubble-${message.role}`}>
      <p className="chat-text">{message.role === 'assistant' ? withRefs(message.content) : message.content}</p>
      {message.fontes.length > 0 && (
        <details className="chat-sources">
          <summary>Fontes ({message.fontes.length})</summary>
          <ul>
            {message.fontes.map(f => (
              <li key={f.id}><strong>{f.id}</strong> {f.obra}, p. {f.pagina}</li>
            ))}
          </ul>
        </details>
      )}
    </div>
  </li>
);

/** Chat para perguntar sobre o próprio mapa (plano Mestre). Feito primeiro para o celular. */
export const ChatSection = ({ onBack }: { onBack: () => void }) => {
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [limits, setLimits] = useState<ChatLimits | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [text, setText] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [lastQuestion, setLastQuestion] = useState('');
  const [confirmClear, setConfirmClear] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);
  const areaRef = useRef<HTMLTextAreaElement>(null);

  const load = useCallback(async () => {
    setStatus('loading');
    try {
      const h = await apiService.getChatHistory();
      setLimits(h);
      setMessages(h.mensagens);
      setStatus('ready');
    } catch {
      setStatus('error');
    }
  }, []);

  useEffect(() => { void load(); }, [load]);
  useEffect(() => {
    document.body.classList.add('chat-open');
    return () => document.body.classList.remove('chat-open');
  }, []);
  useEffect(() => { endRef.current?.scrollIntoView?.({ block: 'end', behavior: 'smooth' }); }, [messages, sending]);
  useEffect(() => {
    if (!confirmClear) return undefined;
    const timer = setTimeout(() => setConfirmClear(false), 4000);
    return () => clearTimeout(timer);
  }, [confirmClear]);

  const send = async (question: string) => {
    const q = question.trim();
    if (!q || sending) return;
    setError('');
    setLastQuestion(q);
    setText('');
    setMessages(prev => [...prev, { role: 'user', content: q, fontes: [] }]);
    setSending(true);
    try {
      const r = await apiService.sendChatMessage(q);
      setMessages(prev => [...prev, { role: 'assistant', content: r.answer, fontes: r.fontes }]);
      setLimits(r);
    } catch (e) {
      setMessages(prev => prev.slice(0, -1)); // a pergunta volta para a caixa, para tentar de novo sem digitar tudo
      setText(q);
      setError(e instanceof Error && e.message ? e.message : 'Não foi possível enviar agora. Tente de novo.');
    } finally {
      setSending(false);
    }
  };

  const clear = async () => {
    if (!confirmClear) { setConfirmClear(true); return; }
    try {
      await apiService.clearChatHistory();
      setMessages([]);
      setConfirmClear(false);
    } catch {
      setError('Não foi possível apagar a conversa agora.');
    }
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void send(text); }
  };

  const onInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setText(e.target.value);
    const el = areaRef.current;
    if (el) { el.style.height = 'auto'; el.style.height = `${Math.min(el.scrollHeight, 120)}px`; }
  };

  const header = (
    <div className="chat-header">
      <div>
        <h2 className="section-title">Pergunte ao seu mapa</h2>
        <p className="section-subtitle">Respostas com base no seu mapa astral, na sua numerologia e em livros citados.</p>
      </div>
      <button type="button" onClick={onBack} className="section-back-button">
        <UIIcons.ArrowLeft size={18} />
        Voltar
      </button>
    </div>
  );

  if (status === 'loading') {
    return <section className="chat">{header}<p className="chat-state" role="status">Carregando sua conversa…</p></section>;
  }
  if (status === 'error' || !limits) {
    return (
      <section className="chat">
        {header}
        <div className="chat-state" role="alert">
          <p>Não foi possível abrir o chat agora.</p>
          <button type="button" className="chat-btn" onClick={() => void load()}>Tentar de novo</button>
        </div>
      </section>
    );
  }
  if (!limits.habilitado) {
    return (
      <section className="chat">
        {header}
        <div className="chat-locked">
          <span className="chat-locked-icon" aria-hidden="true"><UIIcons.MessageCircle size={28} /></span>
          <h3>O chat faz parte do plano Mestre</h3>
          <p>Com ele você conversa com o seu mapa e pergunta o que quiser, em linguagem simples. Por exemplo:</p>
          <ul>{SUGGESTIONS.map(s => <li key={s}>“{s}”</li>)}</ul>
        </div>
      </section>
    );
  }

  const out = limits.restantes <= 0;
  const left = limits.restantes;
  return (
    <section className="chat">
      {header}
      <div className="chat-top">
        <p className={`chat-quota${left <= 10 ? ' chat-quota-low' : ''}`}>
          {out ? 'Você usou todas as perguntas deste mês.' : `Restam ${left} ${left === 1 ? 'pergunta' : 'perguntas'} este mês.`}
        </p>
        {messages.length > 0 && (
          <button type="button" className="chat-link" onClick={() => void clear()}>
            {confirmClear ? 'Toque de novo para apagar' : 'Limpar conversa'}
          </button>
        )}
      </div>
      <p className="chat-note">Respostas feitas por IA, a partir dos seus dados e de livros. Não substituem orientação profissional.</p>

      {messages.length === 0 && !sending ? (
        <div className="chat-empty">
          <p className="chat-empty-title">Pergunte o que quiser sobre o seu mapa. Toque em uma ideia:</p>
          <div className="chat-chips">
            {SUGGESTIONS.map(s => (
              <button key={s} type="button" className="chat-chip" disabled={out} onClick={() => void send(s)}>{s}</button>
            ))}
          </div>
        </div>
      ) : (
        <ol className="chat-list" role="log" aria-live="polite" aria-label="Conversa">
          {messages.map((m, i) => <Bubble key={m.id ?? `${m.role}-${i}`} message={m} />)}
          {sending && (
            <li className="chat-row chat-row-assistant">
              <div className="chat-bubble chat-bubble-assistant chat-typing" role="status" aria-label="Pensando">
                <span /><span /><span />
              </div>
            </li>
          )}
        </ol>
      )}
      <div ref={endRef} />

      <div className="chat-composer">
        {error && (
          <p className="chat-error" role="alert">
            {error}{' '}
            {lastQuestion && <button type="button" className="chat-link" onClick={() => void send(lastQuestion)}>Tentar de novo</button>}
          </p>
        )}
        <form className="chat-form" onSubmit={e => { e.preventDefault(); void send(text); }}>
          <label htmlFor="chat-input" className="chat-sr">Sua pergunta</label>
          <textarea
            id="chat-input" ref={areaRef} className="chat-input" rows={1} value={text} maxLength={MAX_LENGTH}
            placeholder={out ? 'Suas perguntas deste mês acabaram' : 'Escreva sua pergunta'}
            disabled={sending || out} enterKeyHint="send" onChange={onInput} onKeyDown={onKeyDown}
          />
          <button type="submit" className="chat-send" aria-label="Enviar pergunta" disabled={sending || out || !text.trim()}>
            <UIIcons.Send size={20} />
          </button>
        </form>
        {text.length > 400 && <p className="chat-count" aria-live="polite">{text.length}/{MAX_LENGTH}</p>}
      </div>
    </section>
  );
};
