'use client';

import { useState } from 'react';
import Script from 'next/script';
import { ArrowRight, Mail, Star, Zap, Target, Heart, Check } from 'lucide-react';
import { AstroButton } from './astro-button';
import { AstroInput } from './astro-input';
import { COMO_FUNCIONA, EXEMPLO_FICTICIO, RECURSOS_DO_SISTEMA } from '../content/landing-sistema';
import { montarIscaCeu, type Sky } from '../lib/sky-today';
import { track } from '@/lib/analytics';

const classeBotaoPrincipal =
  'flex h-[60px] items-center gap-2 whitespace-nowrap rounded-[14px] border-none bg-linear-to-r from-laranja-2 to-laranja-3 px-6 font-medium text-white shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)] hover:from-laranja-3 hover:to-laranja-4 max-[768px]:w-full max-[768px]:justify-center';

const classeCampoEmail =
  'h-[60px] w-full rounded-[14px] border-[1.818px] border-solid border-border bg-white !pl-12 text-base';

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
    <div className="relative min-h-screen overflow-x-hidden bg-background text-foreground">
      {/* Header */}
      <header className="fixed inset-x-0 top-0 z-[100] border-b border-border bg-background px-8 py-4 shadow-[0_1px_3px_rgba(0,0,0,0.1)] max-[768px]:p-4">
        <div className="mx-auto flex max-w-[1200px] items-center justify-between gap-8 max-[768px]:gap-4">
          <div className="flex items-center gap-3">
            <div className="flex size-12 items-center justify-center rounded-2xl bg-linear-to-br from-primary to-accent text-white shadow-[0_4px_12px_rgba(0,0,0,0.15)]">
              <Star size={28} fill="currentColor" />
            </div>
            <div>
              <h1 className="m-0 font-[family-name:var(--font-serif)] text-base leading-[1.2] font-bold text-foreground">CosmoAstral</h1>
              <p className="m-0 text-base leading-[1.2] text-muted-foreground max-[768px]:text-xs">Sua jornada de autoconhecimento</p>
            </div>
          </div>
          <a
            href="/blog"
            className="ml-auto mr-4 inline-flex min-h-11 items-center px-1 font-semibold text-foreground no-underline hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
          >
            Blog
          </a>
          <AstroButton onClick={() => { track('cta_entrar', { local: 'cabecalho' }); onEnter(); }} className="flex items-center gap-2 rounded-[10px] px-6 py-3 font-medium">
            Entrar
            <ArrowRight size={16} />
          </AstroButton>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative flex min-h-[600px] items-center justify-center overflow-hidden bg-linear-to-b from-noite via-noite-2 to-noite-3 px-8 pt-[120px] pb-20 max-[768px]:min-h-[500px] max-[768px]:px-4 max-[768px]:pt-[100px] max-[768px]:pb-[60px]">
        <div className="pointer-events-none absolute inset-0">
          {Array.from({ length: 20 }).map((_, i) => (
            <div
              key={i}
              className="absolute size-1 animate-estrela rounded-full bg-white"
              style={{
                left: `${Math.random() * 100}%`,
                top: `${Math.random() * 100}%`,
                opacity: Math.random() * 0.5 + 0.3,
                animationDelay: `${Math.random() * 3}s`,
              }}
            />
          ))}
        </div>
        <div className="relative z-[1] w-full max-w-[900px] text-center">
          <div className="mb-8 inline-block rounded-full border border-[rgba(255,137,4,0.3)] bg-[rgba(255,137,4,0.2)] px-4 py-1.5 text-[0.8125rem] font-semibold tracking-[0.08em] text-laranja-claro uppercase">
            🎁 Acesso 100% gratuito ao seu mapa astral completo
          </div>
          <h2 className="m-0 mb-6 text-[3.25rem] leading-[1.15] font-semibold tracking-[-0.02em] text-white max-[768px]:text-[2rem] max-[480px]:text-2xl">
            Descubra os <span className="text-laranja">segredos das estrelas</span> e transforme sua vida
          </h2>
          <p className="mx-auto mt-0 mb-10 max-w-[640px] text-xl leading-[1.4] text-lilas max-[768px]:text-base">
            Entenda quem você realmente é, tome decisões com confiança e alcance seu verdadeiro potencial através da astrologia e numerologia.
          </p>
          <div className="flex flex-wrap justify-center gap-6 max-[768px]:flex-col max-[768px]:gap-3">
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>Grátis para começar</span>
            </div>
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>Sem cartão de crédito</span>
            </div>
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>Acesso imediato</span>
            </div>
          </div>
        </div>
      </section>

      {/* Como funciona */}
      {/* Isca: céu do dia, sem login, com convite para o mapa completo. Some se a API estiver fora. */}
      {isca && (
        <section aria-labelledby="landing-ceu-titulo" className="landing-ceu border-b border-border bg-linear-to-b from-muted to-background px-4 py-12 sm:px-6 sm:py-16">
          <div className="mx-auto max-w-[1200px]">
            <p className="m-0 mb-2 text-sm font-semibold tracking-[0.04em] text-accent uppercase">Céu de hoje · {isca.data}</p>
            <h3 id="landing-ceu-titulo" className="m-0 mb-4 text-[1.75rem] leading-[1.2] text-foreground sm:text-[2.25rem]">{isca.titulo}</h3>
            <ul className="m-0 mb-5 list-disc pl-5 text-base leading-[1.6] text-foreground [&>li+li]:mt-2">
              {isca.luaTexto && <li>{isca.luaTexto}</li>}
              {isca.aspecto && <li>Destaque do dia: {isca.aspecto}.</li>}
            </ul>
            <ul aria-label="Posições dos planetas hoje" className="m-0 mb-7 grid list-none grid-cols-1 gap-2 p-0 sm:grid-cols-2">
              {isca.planetas.map((linha) => (
                <li key={linha} className="rounded-xl border border-border bg-card px-3.5 py-2.5 text-[0.9375rem] text-foreground">{linha}</li>
              ))}
            </ul>
            <p className="m-0 mb-6 text-base leading-[1.5] text-muted-foreground">
              Esse mesmo céu toca o seu mapa de um jeito único. Descubra o seu.
            </p>
            <div className="flex flex-col items-stretch gap-3 sm:flex-row sm:items-center">
              <AstroButton onClick={() => { track('cta_entrar', { local: 'hero' }); onEnter(); }} className={classeBotaoPrincipal}>
                Ver meu mapa
                <ArrowRight size={20} />
              </AstroButton>
              <a
                href="/ceu-de-hoje"
                className="inline-flex min-h-11 items-center justify-center font-semibold text-primary underline underline-offset-[3px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
              >
                Ver o céu completo
              </a>
            </div>
          </div>
        </section>
      )}

      <section>
        <div className="mx-auto max-w-[1200px]">
          <div className="mb-12 text-center">
            <h3 className="m-0 mb-4 text-[1.75rem] leading-[1.2] font-bold tracking-[-0.01em] text-foreground sm:text-[2.5rem]">Como funciona</h3>
          </div>
          <ol className="m-0 mt-8 grid list-none gap-6 p-0 min-[900px]:grid-cols-3">
            {COMO_FUNCIONA.map((item) => (
              <li key={item.passo} className="rounded-2xl border border-border bg-card p-6">
                <span className="inline-flex size-9 items-center justify-center rounded-full bg-accent font-bold text-accent-foreground">{item.passo}</span>
                <h4 className="m-0 mt-3 mb-2 text-xl font-bold">{item.titulo}</h4>
                <p className="m-0 text-base leading-normal">{item.texto}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Demonstração do mapa gratuito (fictícia) */}
      <section>
        <div className="mx-auto max-w-[1200px]">
          <div className="mb-12 text-center">
            <h3 className="m-0 mb-4 text-[1.75rem] leading-[1.2] font-bold tracking-[-0.01em] text-foreground sm:text-[2.5rem]">Veja um exemplo</h3>
            <p className="m-0 mx-auto max-w-[672px] text-lg text-muted-foreground">Exemplo ilustrativo, com dados fictícios.</p>
          </div>
          <div className="mt-8 rounded-2xl border border-border bg-card p-6">
            <p className="m-0 mb-4 text-base font-semibold">{EXEMPLO_FICTICIO.nome} · {EXEMPLO_FICTICIO.nascimento}</p>
            <div className="grid gap-6 sm:grid-cols-2">
              <div>
                <h4 className="m-0 mb-2 text-lg font-bold">Mapa astral</h4>
                <ul className="m-0 grid list-none gap-2 p-0 text-base">
                  {EXEMPLO_FICTICIO.mapa.map((item) => (
                    <li key={item.label}><strong>{item.label}:</strong> {item.valor}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h4 className="m-0 mb-2 text-lg font-bold">Numerologia</h4>
                <ul className="m-0 grid list-none gap-2 p-0 text-base">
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
      <section className="bg-linear-to-b from-creme to-white px-8 py-20 dark:from-background dark:to-background max-[768px]:px-4 max-[768px]:py-12">
        <div className="mx-auto max-w-[1200px]">
          <div className="mb-12 text-center">
            <h3 className="m-0 mb-4 text-[1.75rem] leading-[1.2] font-bold tracking-[-0.01em] text-foreground sm:text-[2.5rem]">O que você vai conquistar</h3>
            <p className="m-0 mx-auto max-w-[672px] text-lg text-muted-foreground">
              Milhares de pessoas já transformaram suas vidas. Chegou a sua vez.
            </p>
          </div>
          <div className="mb-12 grid grid-cols-[repeat(auto-fit,minmax(280px,1fr))] gap-6 max-[768px]:grid-cols-1">
            <div className="rounded-2xl border border-border bg-white p-8 shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)] dark:bg-card">
              <div className="mb-6 flex size-16 items-center justify-center rounded-2xl bg-linear-to-br from-violeta to-violeta-2 text-white shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)]">
                <Zap size={32} />
              </div>
              <h4 className="m-0 mb-4 text-base font-medium text-foreground">Descubra seu verdadeiro potencial</h4>
              <p className="m-0 text-base leading-[1.6] text-muted-foreground">
                Entenda seus dons naturais, talentos ocultos e o melhor caminho para sua realização pessoal e profissional.
              </p>
            </div>
            <div className="rounded-2xl border border-border bg-white p-8 shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)] dark:bg-card">
              <div className="mb-6 flex size-16 items-center justify-center rounded-2xl bg-linear-to-br from-laranja to-laranja-2 text-white shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)]">
                <Target size={32} />
              </div>
              <h4 className="m-0 mb-4 text-base font-medium text-foreground">Tome decisões com mais confiança</h4>
              <p className="m-0 text-base leading-[1.6] text-muted-foreground">
                Saiba os melhores momentos para agir, investir em relacionamentos e fazer mudanças importantes na vida.
              </p>
            </div>
            <div className="rounded-2xl border border-border bg-white p-8 shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)] dark:bg-card">
              <div className="mb-6 flex size-16 items-center justify-center rounded-2xl bg-linear-to-br from-rosa to-rosa-2 text-white shadow-[0_10px_15px_-3px_rgba(0,0,0,0.1)]">
                <Heart size={32} />
              </div>
              <h4 className="m-0 mb-4 text-base font-medium text-foreground">Melhore seus relacionamentos</h4>
              <p className="m-0 text-base leading-[1.6] text-muted-foreground">
                Compreenda suas dinâmicas afetivas e descubra como se conectar melhor com as pessoas que ama.
              </p>
            </div>
          </div>
          <form onSubmit={handleSubmit} className="mx-auto flex max-w-[448px] items-stretch gap-2">
            <div className="relative flex-1">
              <Mail className="pointer-events-none absolute top-1/2 left-4 z-[1] -translate-y-1/2 text-muted-foreground" size={20} />
              <AstroInput
                type="email"
                placeholder="Digite seu melhor email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className={classeCampoEmail}
              />
            </div>
            <AstroButton type="submit" className={classeBotaoPrincipal}>
              Começar Grátis
              <ArrowRight size={20} />
            </AstroButton>
          </form>
        </div>
      </section>

      {/* O que o sistema entrega */}
      <section className="landing-sistema">
        <div className="mx-auto max-w-[1200px]">
          <div className="mb-12 text-center">
            <h3 className="m-0 mb-4 text-[1.75rem] leading-[1.2] font-bold tracking-[-0.01em] text-foreground sm:text-[2.5rem]">O que você encontra no sistema</h3>
          </div>
          <div className="mt-8 grid gap-5 min-[900px]:grid-cols-3">
            {RECURSOS_DO_SISTEMA.map((recurso) => (
              <div key={recurso.titulo} className="rounded-2xl border border-border bg-card p-6">
                <h4 className="m-0 mb-2 text-xl font-bold">{recurso.titulo}</h4>
                <p className="m-0 text-base leading-[1.5]">{recurso.texto}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="bg-linear-to-b from-cinza-claro to-white px-8 py-20 dark:from-background dark:to-background max-[768px]:px-4 max-[768px]:py-12">
        <div className="mx-auto max-w-[900px] text-center">
          <h3 className="m-0 mb-4 text-base font-normal text-foreground">Pronto para descobrir seu verdadeiro caminho?</h3>
          <p className="m-0 mb-10 text-lg leading-[1.6] text-muted-foreground">
            Não deixe para depois. Comece hoje sua jornada de autoconhecimento e desbloqueie todo o seu potencial.
          </p>
          <form onSubmit={handleSubmit} className="mx-auto mb-8 flex max-w-[512px] items-stretch gap-2 max-[768px]:flex-col">
            <div className="relative flex-1">
              <Mail className="pointer-events-none absolute top-1/2 left-4 z-[1] -translate-y-1/2 text-muted-foreground" size={20} />
              <AstroInput
                type="email"
                placeholder="Digite seu melhor email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className={classeCampoEmail}
              />
            </div>
            <AstroButton type="submit" className={classeBotaoPrincipal}>
              Começar Grátis
              <ArrowRight size={20} />
            </AstroButton>
          </form>
          <div className="flex flex-wrap justify-center gap-6 max-[768px]:flex-col max-[768px]:gap-3">
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>100% Gratuito para começar</span>
            </div>
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>Sem cartão de crédito</span>
            </div>
            <div className="flex items-center gap-2 text-base text-lilas">
              <Check size={16} className="text-verde" />
              <span>Acesso imediato</span>
            </div>
          </div>
        </div>
      </section>

      {/* Convite para o blog (sem artigos na landing) */}
      <section className="landing-blog-cta px-5 py-12 text-center">
        <div className="mx-auto max-w-[40rem]">
          <h3 className="m-0 mb-3 text-[1.75rem] leading-[1.2] font-bold sm:text-[2.5rem]">Quer aprender astrologia com calma?</h3>
          <p className="m-0 mb-6 text-base leading-[1.5]">
            No blog do CosmoAstral, você encontra textos sobre o céu da semana, signos e relacionamentos.
          </p>
          <a
            href="/blog"
            className="inline-flex min-h-12 items-center rounded-xl bg-accent px-6 font-bold text-accent-foreground no-underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
          >
            Ler o blog
          </a>
        </div>
      </section>

      {/* Contato: o serviço de leads monta o formulário dentro de #contato */}
      <section aria-labelledby="landing-contato-titulo" className="mx-auto max-w-[40rem] px-5 py-12">
        <h2 id="landing-contato-titulo" className="m-0 mb-6 text-center text-[1.75rem] leading-[1.2] font-bold sm:text-[2.5rem]">Fale conosco</h2>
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
      <footer className="border-t border-border bg-muted p-8 text-center">
        <nav className="mb-3 flex flex-wrap justify-center gap-4" aria-label="Links do site">
          <a href="/guia-astrologia" className="inline-flex min-h-11 items-center text-foreground">Guia de astrologia</a>
          <a href="/blog" className="inline-flex min-h-11 items-center text-foreground">Blog</a>
          <a href="/ceu-de-hoje" className="inline-flex min-h-11 items-center text-foreground">Céu de hoje</a>
        </nav>
        <p className="m-0 text-base text-muted-foreground">© 2025 CosmoAstral. Desbloqueie os mistérios das suas estrelas.</p>
      </footer>
    </div>
  );
}
