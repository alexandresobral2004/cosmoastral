'use client';

import React, { useState, useEffect } from 'react';
import { ChevronUp } from 'lucide-react';
import '../styles/scroll-to-top.css';

export const ScrollToTop = () => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const toggleVisibility = () => {
      // Mostrar o botão quando o usuário rolar mais de 200px
      const scrollY = window.scrollY || window.pageYOffset || document.documentElement.scrollTop;
      setIsVisible(scrollY > 200);
    };

    // Verificar posição inicial
    toggleVisibility();

    // Adicionar listener de scroll
    window.addEventListener('scroll', toggleVisibility, { passive: true });

    return () => {
      window.removeEventListener('scroll', toggleVisibility);
    };
  }, []);

  const scrollToTop = () => {
    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    });
  };

  if (!isVisible) {
    return null;
  }

  return (
    <button
      onClick={scrollToTop}
      className="scroll-top-btn"
      aria-label="Voltar ao topo"
    >
      <ChevronUp size={24} />
    </button>
  );
};
