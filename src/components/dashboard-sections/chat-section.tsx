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
  'O que é a Casa 8?',
  'Como se calcula o número de expressão?',
  'O que significa Lua minguante?',
];

/** Mesma recusa do backend (motivo `fora_do_tema`): a pergunta não é de astrologia nem de numerologia. */
const FORA_DO_TEMA = 'Só respondo sobre astrologia e numerologia, e sobre o seu mapa. Tente perguntar, por exemplo, sobre a Casa 8 ou o seu Sol.';
const FORA_DO_TEMA_NAO_CONTADA = 'Essa pergunta não é sobre astrologia ou numerologia, então não entrou na sua cota.';

const MAX_LENGTH = 500;

/** Código de erro que o backend envia junto com a mensagem (ex.: `chat_quota_exhausted`). */
const codigoDoErro = (e: unknown): string | undefined =>
  typeof e === 'object' && e !== null && 'code' in e && typeof (e as { code: unknown }).code === 'string'
    ? (e as { code: string }).code
    : undefined;

/** Frase para a tela: a cota e o plano já vêm com texto do backend; o resto ganha frase clara de nova tentativa. */
const mensagemDoErro = (code: string | undefined, e: unknown): string => {
  if (code === 'chat_rate_limited') return 'Aguarde alguns segundos antes de enviar outra pergunta.';
  if (code === 'chat_ai_unavailable') return 'A IA não respondeu agora. Tente de novo em instantes.';
  // TypeError é o que o fetch lança sem rede: a mensagem dele ("Failed to fetch") não serve ao usuário.
  if (e instanceof TypeError) return 'Não foi possível enviar agora. Tente de novo.';
  return e instanceof Error && e.message ? e.message : 'Não foi possível enviar agora. Tente de novo.';
};

/** Dia da renovação em dd/mm. Lido do texto ISO (vem em UTC, dia 1 às 00:00), para não voltar um dia no Brasil. */
const diaDaRenovacao = (renovaEm: string) => {
  const [, mes, dia] = renovaEm.slice(0, 10).split('-');
  return `${dia}/${mes}`;
};

/** A IA marca de onde tirou cada frase com [F1]; o usuário não vê as obras, então os marcadores saem do texto. */
const withoutRefs = (text: string) => text.replace(/[ \t]*\[F\d+(?:\s*[,;\-–]\s*F?\d+)*\]/g, '');

/** Mensagem na tela; `naoContada` marca a resposta que não entrou na cota do mês (`foraDoTema` diz por quê). */
type Mensagem = ChatMessage & { naoContada?: boolean; foraDoTema?: boolean };

const Bubble = ({ message }: { message: Mensagem }) => (
  <li className={`chat-row chat-row-${message.role}`}>
    <div className={`chat-bubble chat-bubble-${message.role}`}>
      <p className="chat-text">{message.role === 'assistant' ? withoutRefs(message.content) : message.content}</p>
      {message.naoContada && (
        <p className="chat-note">{message.foraDoTema ? FORA_DO_TEMA_NAO_CONTADA : 'Esta resposta não foi contada na sua cota.'}</p>
      )}
    </div>
  </li>
);

/** Chat para perguntar sobre o próprio mapa (plano Mestre). Feito primeiro para o celular. */
export const ChatSection = ({ onBack }: { onBack: () => void }) => {
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [limits, setLimits] = useState<ChatLimits | null>(null);
  const [messages, setMessages] = useState<Mensagem[]>([]);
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
      const foraDoTema = r.motivo === 'fora_do_tema';
      setMessages(prev => [...prev, {
        role: 'assistant', content: foraDoTema ? FORA_DO_TEMA : r.answer, fontes: r.fontes,
        naoContada: !r.contada, foraDoTema,
      }]);
      setLimits(r);
    } catch (e) {
      setMessages(prev => prev.slice(0, -1)); // a pergunta volta para a caixa, para tentar de novo sem digitar tudo
      setText(q);
      const code = codigoDoErro(e);
      if (code === 'chat_quota_exhausted') setLimits(l => (l ? { ...l, usadas: l.limite ?? l.usadas, restantes: 0 } : l));
      if (code === 'chat_plan_required') setLimits(l => (l ? { ...l, habilitado: false } : l));
      setError(mensagemDoErro(code, e));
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

  const semLimite = limits.limite === null;
  const left = limits.restantes ?? 0;
  const out = !semLimite && left <= 0;
  return (
    <section className="chat">
      {header}
      <div className="chat-top">
        <p className={`chat-quota${!semLimite && left <= 10 ? ' chat-quota-low' : ''}`}>
          {semLimite
            ? 'Sem limite de perguntas este mês.'
            : out ? 'Você usou todas as perguntas deste mês.' : `Restam ${left} ${left === 1 ? 'pergunta' : 'perguntas'} este mês.`}
        </p>
        {messages.length > 0 && (
          <button type="button" className="chat-clear" onClick={() => void clear()}>
            {confirmClear ? 'Toque de novo para apagar' : 'Limpar conversa'}
          </button>
        )}
      </div>
      {out && <p className="chat-note">Elas voltam em {diaDaRenovacao(limits.renova_em)}.</p>}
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
