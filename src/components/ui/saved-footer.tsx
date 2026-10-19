import React from 'react';
import { UIIcons } from '../ui-icons';
import '../../styles/saved-footer.css';

interface SavedFooterProps {
  language: string;
  /** Quando o texto foi guardado (ISO); vazio = ainda não foi guardado. */
  savedAt?: string | null;
  loading?: boolean;
  onRefresh: () => void;
}

/** Rodapé das interpretações guardadas no banco: mostra a data e deixa o usuário gerar de novo. */
export const SavedFooter = ({ language, savedAt, loading = false, onRefresh }: SavedFooterProps) => {
  const pt = language === 'pt';
  return (
    <div className="saved-footer">
      {savedAt && (
        <p className="saved-footer-at">
          {pt ? 'Salva em ' : 'Saved on '}
          {new Date(savedAt).toLocaleDateString(pt ? 'pt-BR' : 'en-US')}
        </p>
      )}
      <button type="button" className="saved-footer-btn" disabled={loading} onClick={onRefresh}>
        <UIIcons.RefreshCw size={16} />
        {pt ? 'Atualizar interpretação' : 'Update interpretation'}
      </button>
    </div>
  );
};
