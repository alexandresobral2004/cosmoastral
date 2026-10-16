'use client';

import React from 'react';
import type { LucideIcon } from 'lucide-react';
import { UIIcons } from './ui-icons';
import '../styles/pwa.css';

export interface BottomNavItem {
  id: string;
  label: string;
  icon: LucideIcon;
}

interface Props {
  items: BottomNavItem[];
  activeId: string;
  onSelect: (id: string) => void;
  onMore: () => void;
  moreLabel: string;
}

/** Barra de abas no rodapé, só em celular (CSS). A última aba abre o menu completo (sanduíche). */
export const MobileBottomNav = ({ items, activeId, onSelect, onMore, moreLabel }: Props) => (
  <nav className="mbn" aria-label="Navegação principal">
    {items.map((item) => (
      <button
        key={item.id}
        type="button"
        className={`mbn-item${activeId === item.id ? ' active' : ''}`}
        aria-current={activeId === item.id ? 'page' : undefined}
        onClick={() => onSelect(item.id)}
      >
        <item.icon size={22} />
        <span>{item.label}</span>
      </button>
    ))}
    <button type="button" className="mbn-item" onClick={onMore}>
      <UIIcons.Menu size={22} />
      <span>{moreLabel}</span>
    </button>
  </nav>
);
