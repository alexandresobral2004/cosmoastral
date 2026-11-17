'use client';

import { useState } from 'react';
import Script from 'next/script';
import { ArrowRight, Mail, Star, Zap, Target, Heart, Check } from 'lucide-react';
import { AstroButton } from './astro-button';
import { AstroInput } from './astro-input';
import { COMO_FUNCIONA, EXEMPLO_FICTICIO, RECURSOS_DO_SISTEMA } from '../content/landing-sistema';
import { montarIscaCeu, type Sky } from '../lib/sky-today';
import { track } from '@/lib/analytics';
import '../styles/landing-page.css';

interface LandingPageProps {
  onEnter: () => void;
  onGetStarted: () => void;
  sky?: Sky | null;
}

export function LandingPage({ onEnter, onGetStarted, sky = null }: LandingPageProps) {
  const [email, setEmail] = useState('');
  const isca = montarIscaCeu(sky);

  // Debug code removed for production

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (email.trim()) {
      onGetStarted();
    }
  };

  return (
    <div className="landing-page">
      {/* Header */}
      <header className="landing-header">
        <div className="landing-header-content">
          <div className="landing-logo">
            <div className="landing-logo-icon">
              <Star size={28} fill="currentColor" />
            </div>
            <div className="landing-logo-text">
              <h1>CosmoAstral</h1>
              <p>Sua jornada de autoconhecimento</p>
            </div>
          </div>
          <a href="/blog" className="landing-header-link">Blog</a>
          <AstroButton onClick={() => { track('cta_entrar', { local: 'cabecalho' }); onEnter(); }} className="landing-header-cta">
            Entrar
            <ArrowRight size={16} />
          </AstroButton>
        </div>
      </header>

      {/* Hero Section */}
      <section className="landing-hero">
        <div className="landing-hero-stars">
          {Array.from({ length: 20 }).map((_, i) => (
            <div
              key={i}
              className="landing-star"
              style={{
                left: `${Math.random() * 100}%`,
                top: `${Math.random() * 100}%`,
                opacity: Math.random() * 0.5 + 0.3,
                animationDelay: `${Math.random() * 3}s`,
              }}
            />
          ))}
        </div>
        <div className="landing-hero-content">
          <div className="landing-hero-badge">
            🎁 Acesso 100% gratuito ao seu mapa astral completo
          </div>
          <h2 className="landing-hero-title">
            Descubra os <span className="landing-hero-title-accent">segredos das estrelas</span> e transforme sua vida
          </h2>
          <p className="landing-hero-description">
            Entenda quem você realmente é, tome decisões com confiança e alcance seu verdadeiro potencial através da astrologia e numerologia.
          </p>
          <div className="landing-hero-trust">
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>Grátis para começar</span>
            </div>
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>Sem cartão de crédito</span>
            </div>
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>Acesso imediato</span>
            </div>
          </div>
        </div>
      </section>

      {/* Como funciona */}
      {/* Isca: céu do dia, sem login, com convite para o mapa completo. Some se a API estiver fora. */}
      {isca && (
        <section className="landing-ceu" aria-labelledby="landing-ceu-titulo">
          <div className="landing-benefits-content">
            <p className="landing-ceu-data">Céu de hoje · {isca.data}</p>
            <h3 id="landing-ceu-titulo" className="landing-ceu-titulo">{isca.titulo}</h3>
            <ul className="landing-ceu-lista">
              {isca.luaTexto && <li>{isca.luaTexto}</li>}
              {isca.aspecto && <li>Destaque do dia: {isca.aspecto}.</li>}
            </ul>
            <ul className="landing-ceu-planetas" aria-label="Posições dos planetas hoje">
              {isca.planetas.map((linha) => (
                <li key={linha}>{linha}</li>
              ))}
            </ul>
            <p className="landing-ceu-convite">
              Esse mesmo céu toca o seu mapa de um jeito único. Descubra o seu.
            </p>
            <div className="landing-ceu-acoes">
              <AstroButton onClick={() => { track('cta_entrar', { local: 'hero' }); onEnter(); }} className="landing-hero-button">
                Ver meu mapa
                <ArrowRight size={20} />
              </AstroButton>
              <a href="/ceu-de-hoje" className="landing-ceu-link">Ver o céu completo</a>
            </div>
          </div>
        </section>
      )}

      <section className="landing-como-funciona">
        <div className="landing-benefits-content">
          <div className="landing-section-header">
            <h3 className="landing-section-title">Como funciona</h3>
          </div>
          <ol className="landing-passos">
            {COMO_FUNCIONA.map((item) => (
              <li key={item.passo} className="landing-passo">
                <span className="landing-passo-numero">{item.passo}</span>
                <h4 className="landing-passo-titulo">{item.titulo}</h4>
                <p className="landing-passo-texto">{item.texto}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Demonstração do mapa gratuito (fictícia) */}
      <section className="landing-demo">
        <div className="landing-benefits-content">
          <div className="landing-section-header">
            <h3 className="landing-section-title">Veja um exemplo</h3>
            <p className="landing-section-description">Exemplo ilustrativo, com dados fictícios.</p>
          </div>
          <div className="landing-demo-card">
            <p className="landing-demo-nome">{EXEMPLO_FICTICIO.nome} · {EXEMPLO_FICTICIO.nascimento}</p>
            <div className="landing-demo-grid">
              <div>
                <h4 className="landing-demo-subtitulo">Mapa astral</h4>
                <ul className="landing-demo-lista">
                  {EXEMPLO_FICTICIO.mapa.map((item) => (
                    <li key={item.label}><strong>{item.label}:</strong> {item.valor}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h4 className="landing-demo-subtitulo">Numerologia</h4>
                <ul className="landing-demo-lista">
                  {EXEMPLO_FICTICIO.numerologia.map((item) => (
                    <li key={item.label}><strong>{item.label}:</strong> {item.valor}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="landing-benefits">
        <div className="landing-benefits-content">
          <div className="landing-section-header">
            <h3 className="landing-section-title">O que você vai conquistar</h3>
            <p className="landing-section-description">
              Milhares de pessoas já transformaram suas vidas. Chegou a sua vez.
            </p>
          </div>
          <div className="landing-benefits-grid">
            <div className="landing-benefit-card">
              <div className="landing-benefit-icon landing-benefit-icon-purple">
                <Zap size={32} />
              </div>
              <h4 className="landing-benefit-title">Descubra seu verdadeiro potencial</h4>
              <p className="landing-benefit-description">
                Entenda seus dons naturais, talentos ocultos e o melhor caminho para sua realização pessoal e profissional.
              </p>
            </div>
            <div className="landing-benefit-card">
              <div className="landing-benefit-icon landing-benefit-icon-orange">
                <Target size={32} />
              </div>
              <h4 className="landing-benefit-title">Tome decisões com mais confiança</h4>
              <p className="landing-benefit-description">
                Saiba os melhores momentos para agir, investir em relacionamentos e fazer mudanças importantes na vida.
              </p>
            </div>
            <div className="landing-benefit-card">
              <div className="landing-benefit-icon landing-benefit-icon-pink">
                <Heart size={32} />
              </div>
              <h4 className="landing-benefit-title">Melhore seus relacionamentos</h4>
              <p className="landing-benefit-description">
                Compreenda suas dinâmicas afetivas e descubra como se conectar melhor com as pessoas que ama.
              </p>
            </div>
          </div>
          <form onSubmit={handleSubmit} className="landing-benefits-cta">
            <div className="landing-hero-input-wrapper">
              <Mail className="landing-hero-input-icon" size={20} />
              <AstroInput
                type="email"
                placeholder="Digite seu melhor email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="landing-hero-input"
              />
            </div>
            <AstroButton type="submit" className="landing-hero-button">
              Começar Grátis
              <ArrowRight size={20} />
            </AstroButton>
          </form>
        </div>
      </section>

      {/* O que o sistema entrega */}
      <section className="landing-sistema">
        <div className="landing-benefits-content">
          <div className="landing-section-header">
            <h3 className="landing-section-title">O que você encontra no sistema</h3>
          </div>
          <div className="landing-sistema-grid">
            {RECURSOS_DO_SISTEMA.map((recurso) => (
              <div key={recurso.titulo} className="landing-sistema-card">
                <h4 className="landing-sistema-titulo">{recurso.titulo}</h4>
                <p className="landing-sistema-texto">{recurso.texto}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="landing-final-cta">
        <div className="landing-final-cta-content">
          <h3 className="landing-final-cta-title">Pronto para descobrir seu verdadeiro caminho?</h3>
          <p className="landing-final-cta-description">
            Não deixe para depois. Comece hoje sua jornada de autoconhecimento e desbloqueie todo o seu potencial.
          </p>
          <form onSubmit={handleSubmit} className="landing-hero-cta">
            <div className="landing-hero-input-wrapper">
              <Mail className="landing-hero-input-icon" size={20} />
              <AstroInput
                type="email"
                placeholder="Digite seu melhor email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="landing-hero-input"
              />
            </div>
            <AstroButton type="submit" className="landing-hero-button">
              Começar Grátis
              <ArrowRight size={20} />
            </AstroButton>
          </form>
          <div className="landing-hero-trust">
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>100% Gratuito para começar</span>
            </div>
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>Sem cartão de crédito</span>
            </div>
            <div className="landing-hero-trust-item">
              <Check size={16} />
              <span>Acesso imediato</span>
            </div>
          </div>
        </div>
      </section>

      {/* Convite para o blog (sem artigos na landing) */}
      <section className="landing-blog-cta">
        <div className="landing-blog-cta-content">
          <h3 className="landing-blog-cta-title">Quer aprender astrologia com calma?</h3>
          <p className="landing-blog-cta-text">
            No blog do CosmoAstral, você encontra textos sobre o céu da semana, signos e relacionamentos.
          </p>
          <a href="/blog" className="landing-blog-cta-link">Ler o blog</a>
        </div>
      </section>

      {/* Contato: o serviço de leads monta o formulário dentro de #contato */}
      <section className="landing-contato" aria-labelledby="landing-contato-titulo">
        <h2 id="landing-contato-titulo" className="landing-contato-titulo">Fale conosco</h2>
        <div id="contato"></div>
        <Script
          src="https://api-production-9390.up.railway.app/lead.js"
          data-sistema="da0d8cd6-742b-4541-8d1b-d4ffc8431433"
          data-chave="0f719731fc12b82592610b2de4fd1a88ef5af51c7450c38d"
          data-alvo="#contato"
          strategy="afterInteractive"
        />
      </section>

      {/* Footer */}
      <footer className="landing-footer">
        <nav className="landing-footer-links" aria-label="Links do site">
          <a href="/guia-astrologia">Guia de astrologia</a>
          <a href="/blog">Blog</a>
          <a href="/ceu-de-hoje">Céu de hoje</a>
        </nav>
        <p>© 2025 CosmoAstral. Desbloqueie os mistérios das suas estrelas.</p>
      </footer>
    </div>
  );
}

