'use client';

import React, { useState, useRef, useEffect } from 'react';
import { OnboardingData } from './onboarding';
import { WelcomeTour } from './welcome-tour';
import { UIIcons } from './ui-icons';
import { zodiacSigns } from './zodiac-icons';
import { planets } from './planet-icons';
import { useTheme } from './theme-provider';
import { useLanguage } from '../i18n';
import { useInactivityTimeout } from '../hooks/useInactivityTimeout';
import { InactivityWarningModal } from './inactivity-warning-modal';
import { MobileBottomNav } from './mobile-bottom-nav';
import { PwaPrompts } from './pwa/pwa-prompts';
import { apiService } from '../services/api';
import type { DailyGuidance, GuidanceDashboard } from '../services/api';
import { useDayKey } from '../hooks/useDayKey';
import { BestTimingSection } from './best-timing-section';
import { DailyGuidanceCard } from './daily-guidance-card';
import { DailyGuidanceWeek } from './daily-guidance-week';
import { DailyEmailToggle } from './daily-email-toggle';
import { DailyGuidanceCalendar } from './daily-guidance-calendar';

import {
  CompleteBirthChartSection,
  OverviewSection,
  PlanetsSection,
  HousesSection,
  Guide2026Section,
  AspectsSection,
  LunarNodesSection,
  BiorhythmsSection,
  SynastrySection,
  SolarReturnSection,
  NumerologySection,
  ChatSection,
  SubscriptionSection,
  AdminBlogSection,
  AdminUsersSection,
} from './dashboard-sections/lazy';

// Componente de Menu de Configurações
// O botão Sair fica só no menu lateral (dashboard-sidebar-footer)
const SettingsMenu = () => {
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const { theme, toggleTheme } = useTheme();
  const { language, toggleLanguage, t } = useLanguage();

  // Fechar menu ao clicar fora
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="dashboard-settings-menu" ref={menuRef}>
      {/* Botão de Engrenagem */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`dashboard-settings-button ${isOpen ? 'active' : ''}`}
        title={language === 'pt' ? 'Configurações' : 'Settings'}
      >
        <UIIcons.Settings size={20} className={`dashboard-settings-icon ${isOpen ? 'animate-spin-slow' : ''}`} style={{ color: 'inherit' }} />
      </button>

      {/* Menu Dropdown */}
      {isOpen && (
        <div className="dashboard-settings-dropdown">
          {/* Header do Menu */}
          <div className="dashboard-settings-header">
            <p className="dashboard-settings-header-text">
              {language === 'pt' ? 'Configurações' : 'Settings'}
            </p>
          </div>

          {/* Opções */}
          <div className="dashboard-settings-options">
            {/* Toggle de Tema */}
            <button
              onClick={() => {
                toggleTheme();
              }}
              className="dashboard-settings-option"
            >
              <span className="dashboard-settings-option-icon">
              {theme === 'dark' ? (
                <UIIcons.Sun size={18} className="text-amber-500" />
              ) : (
                <UIIcons.Moon size={18} className="text-indigo-500" />
              )}
              </span>
              <span className="dashboard-settings-option-text">
                {language === 'pt' ? 'Modo Noturno' : 'Dark Mode'}
              </span>
              <div className={`dashboard-settings-toggle ${theme === 'dark' ? 'active' : 'inactive'}`}>
                <div className="dashboard-settings-toggle-thumb" />
              </div>
            </button>

            {/* Toggle de Idioma */}
            <button
              onClick={() => {
                toggleLanguage();
              }}
              className="dashboard-settings-option"
            >
              <span className="dashboard-settings-option-icon">
                <span style={{ fontSize: '1.125rem' }}>{language === 'pt' ? '🇧🇷' : '🇺🇸'}</span>
              </span>
              <span className="dashboard-settings-option-text">
                {language === 'pt' ? 'Idioma' : 'Language'}
              </span>
              <span className="dashboard-settings-option-badge">
                {language === 'pt' ? 'PT' : 'EN'}
              </span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

interface CosmosDashboardProps {
  userData: OnboardingData;
  onViewInterpretation: (topic: string) => void;
  onLogout: () => void;
  onUserUpdate?: (data: OnboardingData) => void;
}

// Frase do hero vinda da leitura do dia (sem signo, planeta ou fase fixos)
const heroDoDia = (guidance: DailyGuidance | null | undefined, language: string): string => {
  const pt = language === 'pt';
  if (guidance === undefined) return pt ? 'Carregando sua leitura do dia…' : "Loading today's reading…";
  if (guidance === null) return pt ? 'Disponível depois de cadastrar seu mapa.' : 'Available after you add your chart.';

  const { energy, moon } = guidance.dashboard;
  const partes = [pt ? `Energia ${energy.label.toLowerCase()} hoje.` : `Energy ${energy.label} today.`];
  if (moon.sign) {
    const foraDeCurso = moon.void_of_course.active;
    const fim = moon.void_of_course.ends_at;
    const lua = pt
      ? `${moon.phase ?? 'Lua'} em ${moon.sign}${foraDeCurso ? `, fora de curso${fim ? ` até ${fim}` : ''}` : ''}`
      : `Moon in ${moon.sign}${foraDeCurso ? `, void of course${fim ? ` until ${fim}` : ''}` : ''}`;
    partes.push(`${lua}.`);
  }
  return partes.join(' ');
};

export const CosmosDashboard = ({ userData, onViewInterpretation, onLogout }: CosmosDashboardProps) => {
  const [activeSection, setActiveSection] = useState('inicio');
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  // Plano gratuito sem premium só vê Planos; enquanto a resposta não chega, nada é bloqueado
  const [hasAccess, setHasAccess] = useState(true);
  const { language, t } = useLanguage();
  const { theme } = useTheme(); // Adicionar acesso ao tema
  
  // Estado para calendário
  const [currentMonth, setCurrentMonth] = useState(new Date().getMonth());
  const [currentYear, setCurrentYear] = useState(new Date().getFullYear());
  
  // Estado para notificações
  const [showNotifications, setShowNotifications] = useState(false);
  
  // Estado para modal de aviso de inatividade
  const [showInactivityWarning, setShowInactivityWarning] = useState(false);
  const [warningCountdown, setWarningCountdown] = useState(60); // 1 minuto em segundos
  
  // Estado para informações do dia atual
  const [dailyInfo, setDailyInfo] = useState<{
    date: string;
    day_name: string;
    day: number;
    month: string;
    year: number;
    moon_phase: string;
    moon_sign: string;
    moon_phase_description: string;
  } | null>(null);
  // Leitura do dia que alimenta o painel: undefined = carregando, null = sem leitura (sem mapa ou sem rede)
  const [guidance, setGuidance] = useState<DailyGuidance | null | undefined>(undefined);
  const dayKey = useDayKey();
  // Só mostra o alerta quando a leitura diária confirma que Mercúrio está retrógrado.
  const mercuryRetrograde = guidance?.sky.mercury_retrograde ?? false;

  // Sistema de timeout de inatividade
  // Timeout de 10 minutos de inatividade com aviso de 1 minuto antes
  useInactivityTimeout({
    timeout: 10 * 60 * 1000, // 10 minutos de inatividade total
    warningTime: 1 * 60 * 1000, // Avisar 1 minuto antes (9 minutos de inatividade)
    onWarning: (remainingSeconds) => {
      console.log(`[CosmosDashboard] Aviso de inatividade: ${remainingSeconds} segundos restantes`);
      setWarningCountdown(remainingSeconds);
      setShowInactivityWarning(true);
    },
    onTimeout: () => {
      console.log('[CosmosDashboard] Sessão expirada por inatividade - fazendo logout');
      setShowInactivityWarning(false);
      onLogout();
    },
    enabled: true // Sempre ativo quando o dashboard está montado
  });

  // Handler para continuar conectado
  const handleContinueSession = () => {
    console.log('[CosmosDashboard] Usuário escolheu continuar conectado - resetando timer');
    setShowInactivityWarning(false);
    // O hook já reseta o timer automaticamente ao detectar atividade
    // Ao clicar no botão, o evento de click já dispara o reset do timer
  };

  // Handlers para calendário
  const handlePreviousMonth = () => {
    if (currentMonth === 0) {
      setCurrentMonth(11);
      setCurrentYear(currentYear - 1);
    } else {
      setCurrentMonth(currentMonth - 1);
    }
  };

  const handleNextMonth = () => {
    if (currentMonth === 11) {
      setCurrentMonth(0);
      setCurrentYear(currentYear + 1);
    } else {
      setCurrentMonth(currentMonth + 1);
    }
  };

  // Buscar informações do dia atual
  useEffect(() => {
    const fetchDailyInfo = async () => {
      try {
        const info = await apiService.getDailyInfo({
          latitude: userData.coordinates?.latitude,
          longitude: userData.coordinates?.longitude
        });
        setDailyInfo(info);
      } catch (error) {
        console.error('[CosmosDashboard] Erro ao buscar informações do dia:', error);
        // Em caso de erro, usar data atual como fallback
        const now = new Date();
        const daysOfWeek = ['Domingo', 'Segunda-feira', 'Terça-feira', 'Quarta-feira', 
                           'Quinta-feira', 'Sexta-feira', 'Sábado'];
        const months = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
                      'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
        setDailyInfo({
          date: `${daysOfWeek[now.getDay()]}, ${now.getDate()} de ${months[now.getMonth()]} de ${now.getFullYear()}`,
          day_name: daysOfWeek[now.getDay()],
          day: now.getDate(),
          month: months[now.getMonth()],
          year: now.getFullYear(),
          moon_phase: '—',
          moon_sign: '—',
          moon_phase_description: '—'
        });
      }
    };
    
    fetchDailyInfo();
  // Refaz ao virar o dia de Brasília (dayKey), no lugar do intervalo com localStorage
  }, [userData.coordinates, dayKey]);

  // Handler para notificações
  const handleNotificationsClick = () => {
    setShowNotifications(!showNotifications);
    // TODO: Implementar painel de notificações
    console.log('Notificações:', showNotifications ? 'fechando' : 'abrindo');
  };

  // Handler para ver todos (compatibilidade)
  const handleViewAllCompatibility = () => {
    // TODO: Implementar navegação para página completa de compatibilidade
    console.log('Ver todos os contatos de compatibilidade');
    // Por enquanto, apenas log. Pode ser implementado como navegação para uma seção específica
  };

  // Menu de administração (blog): só aparece para os e-mails em ADMIN_EMAILS
  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const admin = await apiService.getAdminStatus();
        if (alive) setIsAdmin(admin === true);
      } catch {
        if (alive) setIsAdmin(false);
      }
    })();
    return () => { alive = false; };
  }, []);

  // Acesso (plano) e se já viu as boas-vindas; o guia só abre depois das duas respostas
  const [showWelcome, setShowWelcome] = useState(false);
  useEffect(() => {
    let alive = true;
    (async () => {
      const [mine, me] = await Promise.all([
        apiService.getBillingMe().catch(() => null),
        apiService.getCurrentUser().catch(() => null),
      ]);
      if (!alive) return;
      setHasAccess(mine ? mine.acesso !== false : true);
      if (me && !me.welcome_seen_at) setShowWelcome(true);
    })();
    return () => { alive = false; };
  }, []);

  const finishWelcome = (toPlans: boolean) => {
    setShowWelcome(false);
    void apiService.markWelcomeSeen().catch(() => undefined); // melhor esforço: se falhar, o guia volta na próxima entrada
    if (toPlans) setActiveSection('assinatura');
  };

  useEffect(() => {
    if (!hasAccess) setActiveSection('assinatura');
  }, [hasAccess]);

  // Ícone do signo do usuário baseado no signo solar
  const userSunSign = userData.sunSign || 'Áries';
  const UserZodiacIcon = zodiacSigns.find(z => z.name === userSunSign)?.icon || zodiacSigns[0].icon;

  // Menu items para sidebar com traduções
  const menuItems = [
    { id: 'inicio', label: t('menu', 'home'), icon: UIIcons.Home },
    { id: 'mapa-completo', label: t('menu', 'fullChart'), icon: UIIcons.BookOpen, badge: t('menu', 'new'), highlight: true },
    { id: 'visao-geral', label: t('menu', 'overview'), icon: UIIcons.Eye },
    { id: 'revolucao-solar', label: t('menu', 'solarReturn'), icon: UIIcons.Sun },
    { id: 'mapa-numerologico', label: t('menu', 'numerologyMap'), icon: UIIcons.Hash },
    { id: 'chat', label: t('menu', 'chat'), icon: UIIcons.MessageCircle, badge: 'Mestre' },
    { id: 'assinatura', label: t('menu', 'plans'), icon: UIIcons.Star },
    { id: 'como-usar', label: t('menu', 'howToUse'), icon: UIIcons.BookOpen },
    { id: 'biorritmos', label: t('menu', 'biorhythms'), icon: UIIcons.Activity },
    { id: 'sinastria', label: t('menu', 'synastry'), icon: UIIcons.Heart },
    { id: 'guia-2026', label: t('menu', 'guide2026'), icon: UIIcons.Calendar },
    { id: 'nodos-lunares', label: t('menu', 'lunarNodes'), icon: UIIcons.Moon },
    { id: 'planetas', label: t('menu', 'planets'), icon: UIIcons.Star },
    { id: 'casas', label: t('menu', 'houses'), icon: UIIcons.Home },
    { id: 'aspectos', label: t('menu', 'aspects'), icon: UIIcons.Sparkles },
  ];
  // Administração (só para administradores): seções dentro do próprio dashboard
  const adminItems = [
    { id: 'admin-blog', label: 'Blog (aprovação)', icon: UIIcons.FileText },
    { id: 'admin-usuarios', label: 'Usuários', icon: UIIcons.Shield },
  ];
  const allItems: Array<(typeof menuItems)[number]> = isAdmin ? [...menuItems, ...adminItems] : menuItems;
  const sidebarItems = hasAccess ? allItems : allItems.filter(item => item.id === 'assinatura' || item.id === 'como-usar');

  // Abas do rodapé no celular: as quatro seções mais usadas (o resto fica no «Menu»)
  const bottomNavItems = ['inicio', 'mapa-completo', 'mapa-numerologico', 'sinastria']
    .map((id) => menuItems.find((m) => m.id === id))
    .filter((m): m is (typeof menuItems)[number] => Boolean(m));

  // Dados do painel vêm da leitura do dia (guidance.dashboard). Enquanto carrega mostra "—";
  // sem leitura (null) as seções de insights, áreas e planetas nem aparecem.
  const dash = guidance?.dashboard;
  const aguarde = guidance === undefined ? 'Carregando…' : '—';
  const ELEMENTO_KEY = { fogo: 'fire', terra: 'earth', ar: 'air', agua: 'water' } as const;
  const descreveFase = (lua: GuidanceDashboard['moon']) => {
    if (lua.void_of_course.active) {
      return `Fora de curso${lua.void_of_course.ends_at ? ` até ${lua.void_of_course.ends_at}` : ''}`;
    }
    return lua.sign ? `em ${lua.sign}` : '—';
  };

  // isDark: true = fundo escuro (texto branco), false = fundo claro (texto preto)
  const insights = [
    {
      id: 'energia',
      title: t('insights', 'dayEnergy'),
      value: dash ? `${dash.energy.score}/10` : '—',
      description: dash ? dash.energy.label : aguarde,
      icon: UIIcons.Zap,
      bgColor: 'bg-orange-50 dark:bg-orange-950/50 border-orange-200 dark:border-orange-800',
      accentColor: '#EA580C', // orange-600
      iconBg: 'bg-orange-100 dark:bg-orange-900/50',
    },
    {
      id: 'signo',
      title: t('insights', 'daySign'),
      value: dash?.moon.sign ?? '—',
      description: dash ? (dash.moon.ruler ? `Regência de ${dash.moon.ruler}` : '—') : aguarde,
      icon: zodiacSigns.find((z) => z.name === dash?.moon.sign)?.icon ?? UIIcons.Moon,
      bgColor: 'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-200 dark:border-emerald-800',
      accentColor: '#059669', // emerald-600
      iconBg: 'bg-emerald-100 dark:bg-emerald-900/50',
    },
    {
      id: 'fase-lunar',
      title: t('insights', 'lunarPhase'),
      value: dash?.moon.phase ?? '—',
      description: dash ? descreveFase(dash.moon) : aguarde,
      icon: UIIcons.Moon,
      bgColor: 'bg-indigo-50 dark:bg-indigo-950/50 border-indigo-200 dark:border-indigo-800',
      accentColor: '#4F46E5', // indigo-600
      iconBg: 'bg-indigo-100 dark:bg-indigo-900/50',
    },
    {
      id: 'elemento',
      title: t('insights', 'element'),
      value: dash?.moon.element ? t('elements', ELEMENTO_KEY[dash.moon.element]) : '—',
      description: dash ? (dash.moon.element ? `Favorece ${dash.moon.element_themes.join(' e ')}` : '—') : aguarde,
      icon: UIIcons.Globe,
      bgColor: 'bg-teal-50 dark:bg-teal-950/50 border-teal-200 dark:border-teal-800',
      accentColor: '#0D9488', // teal-600
      iconBg: 'bg-teal-100 dark:bg-teal-900/50',
    },
  ];

  // isDark: true = fundo escuro (texto branco), false = fundo claro (texto preto)
  const areas = [
    {
      id: 'amor',
      title: t('areas', 'loveRelationships'),
      intensity: dash?.areas.amor.score ?? 0,
      description: dash ? dash.areas.amor.label : aguarde,
      icon: UIIcons.Heart,
      color: 'bg-red-500',
      accentColor: '#DC2626', // red-600
      bgColor: 'bg-red-50 dark:bg-red-950/50 border-red-200 dark:border-red-800',
      iconBg: 'bg-red-100 dark:bg-red-900/50',
    },
    {
      id: 'carreira',
      title: t('areas', 'careerFinances'),
      intensity: dash?.areas.carreira.score ?? 0,
      description: dash ? dash.areas.carreira.label : aguarde,
      icon: UIIcons.Briefcase,
      color: 'bg-amber-500',
      accentColor: '#D97706', // amber-600
      bgColor: 'bg-amber-50 dark:bg-amber-950/50 border-amber-200 dark:border-amber-800',
      iconBg: 'bg-amber-100 dark:bg-amber-900/50',
    },
    {
      id: 'saude',
      title: t('areas', 'healthWellbeing'),
      intensity: dash?.areas.saude.score ?? 0,
      description: dash ? dash.areas.saude.label : aguarde,
      icon: UIIcons.Activity,
      color: 'bg-emerald-500',
      accentColor: '#059669', // emerald-600
      bgColor: 'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-200 dark:border-emerald-800',
      iconBg: 'bg-emerald-100 dark:bg-emerald-900/50',
    },
    {
      id: 'familia',
      title: t('areas', 'familyFriends'),
      intensity: dash?.areas.familia.score ?? 0,
      description: dash ? dash.areas.familia.label : aguarde,
      icon: UIIcons.Users,
      color: 'bg-purple-500',
      accentColor: '#9333EA', // purple-600
      bgColor: 'bg-purple-50 dark:bg-purple-950/50 border-purple-200 dark:border-purple-800',
      iconBg: 'bg-purple-100 dark:bg-purple-900/50',
    },
  ];

  const planetaryPositions = (dash?.planets ?? []).map((p) => ({
    planet: p.planet,
    sign: p.sign,
    status: t('planets', p.retrograde ? 'retrograde' : 'direct'),
    icon: planets.find((x) => x.name === p.planet)?.icon ?? UIIcons.Star,
  }));

  // Dados do calendário (mini calendário novembro 2025)
  const calendarDays = [
    { day: 1, events: false },
    { day: 2, events: false },
    { day: 3, events: false },
    { day: 4, events: false },
    { day: 5, events: false },
    { day: 6, events: false },
    { day: 7, events: false },
    { day: 8, events: false },
    { day: 9, events: false },
    { day: 10, events: false },
    { day: 11, events: false },
    { day: 12, events: false },
    { day: 13, events: false },
    { day: 14, events: false },
    { day: 15, events: false },
    { day: 16, events: false },
    { day: 17, events: false },
    { day: 18, events: false },
    { day: 19, events: false },
    { day: 20, events: false },
    { day: 21, events: false },
    { day: 22, events: false },
    { day: 23, events: false },
    { day: 24, events: true, current: true },  // Dia atual
    { day: 25, events: false },
    { day: 26, events: false },
    { day: 27, events: false },
    { day: 28, events: false },
    { day: 29, events: false },
    { day: 30, events: false },
  ];

  // Dias da semana traduzidos
  const weekDays = language === 'pt' 
    ? ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'] 
    : ['S', 'M', 'T', 'W', 'T', 'F', 'S'];

  // Textos traduzidos
  const texts = {
    moonIn: language === 'pt' ? 'Lua em' : 'Moon in',
    asc: language === 'pt' ? 'Asc.' : 'Asc.',
    november: language === 'pt' ? 'Novembro' : 'November',
    of: language === 'pt' ? 'de' : '',
    fullMoon: t('alerts', 'fullMoon'),
    mercuryDirect: t('alerts', 'mercuryDirect'),
    yourCelestialGuide: t('dashboard', 'yourCelestialGuide'),
    welcome: t('dashboard', 'welcome'),
    astralForecast: t('dashboard', 'astralForecast'),
    todayInsights: t('dashboard', 'todayInsights'),
    forecastByArea: t('dashboard', 'forecastByArea'),
    planetaryPositions: t('dashboard', 'planetaryPositions'),
    compatibility: t('dashboard', 'compatibility'),
    intensity: t('insights', 'intensity'),
    mercuryRetrograde: t('alerts', 'mercuryRetrograde'),
    closePeople: t('compatibilitySection', 'closePeople'),
    affinity: t('compatibilitySection', 'affinity'),
    viewAll: t('compatibilitySection', 'viewAll'),
    footer: t('footer', 'copyright'),
    // Usar dados dinâmicos do dia atual (ou fallback se não carregado)
    heroText: heroDoDia(guidance, language),
  };

  return (
    <div className="dashboard-container">
      {/* ===== BOTÃO HAMBÚRGUER (MOBILE) ===== */}
      <button
        className="dashboard-mobile-menu-button"
        onClick={() => setIsSidebarOpen(!isSidebarOpen)}
        aria-label="Toggle menu"
      >
        <UIIcons.Menu size={24} />
      </button>

      {/* ===== OVERLAY ESCURO (MOBILE) ===== */}
      {isSidebarOpen && (
        <div 
          className="dashboard-sidebar-overlay"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}

      {/* ===== SIDEBAR FIXA À ESQUERDA ===== */}
      <aside className={`dashboard-sidebar ${isSidebarOpen ? 'open' : ''}`}>
        {/* Perfil do Usuário - Centralizado */}
        <div className="dashboard-sidebar-profile">
          <div className="dashboard-sidebar-profile-content">
            {/* Avatar centralizado */}
            <div className="dashboard-sidebar-avatar">
              <div className="dashboard-sidebar-avatar-circle">
                <UIIcons.User size={40} className="text-primary" />
              </div>
              {/* Status indicator */}
              <div className="dashboard-sidebar-status"></div>
            </div>
            {/* Nome centralizado */}
            <h3 className="dashboard-sidebar-name">{userData.name || 'Maria Silva'}</h3>
            {/* Info do signo */}
            <div className="dashboard-sidebar-info">
              <UserZodiacIcon size={16} className="text-primary" />
              <span>{texts.moonIn} {userData.moonSign || 'N/A'} • {texts.asc} {userData.ascendant || 'N/A'}</span>
            </div>
          </div>
        </div>

        {/* Navegação */}
        <nav className="dashboard-sidebar-nav">
          {sidebarItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                if (item.id === 'como-usar') setShowWelcome(true);
                else setActiveSection(item.id);
                setIsSidebarOpen(false); // Fechar sidebar ao clicar em um item (mobile)
              }}
              className={`dashboard-sidebar-menu-item ${activeSection === item.id ? 'active' : ''}`}
            >
              <item.icon size={20} />
              <span className="dashboard-sidebar-menu-item-label">{item.label}</span>
              {item.badge && (
                <span className="dashboard-sidebar-menu-item-badge">
                  {item.badge}
                </span>
              )}
            </button>
          ))}
        </nav>

        {/* Mini Calendário */}
        <div className="dashboard-sidebar-calendar">
          <div className="dashboard-sidebar-calendar-header">
            <h4 className="dashboard-sidebar-calendar-title">
              {texts.november} {texts.of} 2025
            </h4>
            <div className="dashboard-sidebar-calendar-controls">
              <button 
                className="dashboard-sidebar-calendar-button"
                onClick={handlePreviousMonth}
                title={language === 'pt' ? 'Mês anterior' : 'Previous month'}
              >
                <UIIcons.ChevronLeft size={16} className="text-muted-foreground" />
              </button>
              <button 
                className="dashboard-sidebar-calendar-button"
                onClick={handleNextMonth}
                title={language === 'pt' ? 'Próximo mês' : 'Next month'}
              >
                <UIIcons.ChevronRight size={16} className="text-muted-foreground" />
              </button>
            </div>
          </div>
          
          {/* Grid calendário */}
          <div className="dashboard-sidebar-calendar-grid">
            {weekDays.map((day, i) => (
              <div key={i} className="dashboard-sidebar-calendar-day-header">{day}</div>
            ))}
            {calendarDays.map((dayData, i) => (
              <div
                key={i}
                className={`dashboard-sidebar-calendar-day ${dayData.current ? 'current' : ''}`}
              >
                {dayData.day}
                {dayData.events && !dayData.current && (
                  <div style={{
                    position: 'absolute',
                    bottom: 0,
                    left: '50%',
                    transform: 'translateX(-50%)',
                    width: '4px',
                    height: '4px',
                    backgroundColor: 'hsl(var(--accent))',
                    borderRadius: '50%'
                  }}></div>
                )}
              </div>
            ))}
          </div>

          {/* Eventos lunares */}
          <div className="dashboard-sidebar-calendar-events">
            <div className="dashboard-sidebar-calendar-event">
              <UIIcons.Moon size={12} className="text-primary" />
              <span>{texts.fullMoon} (15)</span>
            </div>
            <div className="dashboard-sidebar-calendar-event">
              <UIIcons.Moon size={12} className="text-destructive" />
              <span>{texts.mercuryDirect} (28)</span>
            </div>
          </div>
        </div>

        {/* Sair: fixo no rodapé do menu, sempre à vista (no celular fica acima da barra de abas) */}
        <div className="dashboard-sidebar-footer">
          <button type="button" className="dashboard-sidebar-logout" onClick={onLogout}>
            <UIIcons.LogOut size={20} />
            <span>{language === 'pt' ? 'Sair' : 'Log out'}</span>
          </button>
        </div>
      </aside>

      {/* ===== ÁREA PRINCIPAL (com margin-left para sidebar) ===== */}
      <div className="dashboard-main">
        {/* ===== HEADER SUPERIOR ===== */}
        <header className="dashboard-header">
          <div className="dashboard-header-content">
            {/* Logo */}
            <div className="dashboard-header-logo">
              <div className="dashboard-header-logo-icon">
                <UIIcons.Sparkles size={24} className="text-foreground" />
              </div>
              <div>
                <h1 className="dashboard-header-logo-text">CosmoAstral</h1>
                <p className="dashboard-header-logo-subtitle">{texts.yourCelestialGuide}</p>
              </div>
            </div>

            {/* Barra de Busca */}

            {/* Ações à direita */}
            <div className="dashboard-header-actions">
              {/* Notificações */}
              <button 
                className="dashboard-header-button"
                onClick={handleNotificationsClick}
                title={language === 'pt' ? 'Notificações' : 'Notifications'}
              >
                <UIIcons.Bell size={20} className="text-foreground" />
                <span className="dashboard-header-notification-badge"></span>
              </button>

              {/* Menu de Configurações */}
              <SettingsMenu />
            </div>
          </div>
        </header>

        {/* ===== CONTEÚDO PRINCIPAL ===== */}
        <main className="dashboard-content">
          {/* Renderização condicional baseada na seção ativa */}
          {activeSection === 'mapa-completo' ? (
            <CompleteBirthChartSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'visao-geral' ? (
            <OverviewSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'revolucao-solar' ? (
            <SolarReturnSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'mapa-numerologico' ? (
            <NumerologySection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'chat' ? (
            <ChatSection onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'assinatura' ? (
            <SubscriptionSection onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'planetas' ? (
            <PlanetsSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'casas' ? (
            <HousesSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'guia-2026' ? (
            <Guide2026Section userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'aspectos' ? (
            <AspectsSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'nodos-lunares' ? (
            <LunarNodesSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'biorritmos' ? (
            <BiorhythmsSection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : activeSection === 'sinastria' ? (
            <SynastrySection userData={userData} onBack={() => setActiveSection('inicio')} />
          ) : isAdmin && activeSection === 'admin-blog' ? (
            <AdminBlogSection />
          ) : isAdmin && activeSection === 'admin-usuarios' ? (
            <AdminUsersSection />
          ) : (
          <>
          {/* ===== HERO SECTION ===== */}
          {/* Card sempre com fundo escuro e texto branco, independente do tema */}
          <div className="dashboard-hero">
            {/* Orbes de fundo */}
            <div className="dashboard-hero-orb dashboard-hero-orb-blue"></div>
            <div className="dashboard-hero-orb dashboard-hero-orb-purple"></div>
            
            <div className="dashboard-hero-content">
              <div className="dashboard-hero-badge">
                <UIIcons.Sparkles size={20} className="dashboard-hero-badge-icon" />
                <span className="dashboard-hero-badge-text">{texts.astralForecast}</span>
              </div>
              <h2 className="dashboard-hero-title">
                {texts.welcome}
              </h2>
              <p className="dashboard-hero-text">
                {texts.heroText}
              </p>
              <div className="dashboard-hero-tags">
                <div className="dashboard-hero-tag">
                  <UIIcons.Calendar size={16} className="dashboard-hero-tag-icon" />
                  <span className="dashboard-hero-tag-text">
                    {dailyInfo ? dailyInfo.date : 'Carregando…'}
                  </span>
                </div>
                <div className="dashboard-hero-tag">
                  <UIIcons.Moon size={16} className="dashboard-hero-tag-icon" />
                  <span className="dashboard-hero-tag-text dashboard-hero-tag-text-yellow">
                    {guidance?.sky.moon_phase && guidance.sky.moon_sign
                      ? `${guidance.sky.moon_phase} em ${guidance.sky.moon_sign}`
                      : (dailyInfo ? dailyInfo.moon_phase_description : 'Carregando…')}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* ===== ORIENTAÇÃO DO DIA (astrologia + numerologia) ===== */}
          <DailyGuidanceCard onGuidance={setGuidance} />
          <DailyGuidanceWeek />
          <DailyGuidanceCalendar />
          <DailyEmailToggle />

          {/* ===== INSIGHTS DE HOJE (GRID 4 CARDS) ===== */}
          {guidance === null && <p className="dashboard-section-title">Disponível depois de cadastrar seu mapa</p>}
          {guidance !== null && <div className="dashboard-section">
            <h3 className="dashboard-section-title">{texts.todayInsights}</h3>
            <div className="dashboard-insights-grid" aria-busy={guidance === undefined}>
              {insights.map((insight) => (
                <div
                  key={insight.id}
                  className="dashboard-insight-card"
                >
                  {/* Ícone com fundo contrastante - mantém cor original */}
                  <div className="dashboard-insight-icon-container">
                    <insight.icon size={24} style={{ color: insight.accentColor }} />
                  </div>
                  {/* Textos usando variáveis CSS para contraste automático */}
                  <h4 className="dashboard-insight-title">
                    {insight.title}
                  </h4>
                  <p className="dashboard-insight-value">
                    {insight.value}
                  </p>
                  <p className="dashboard-insight-description">
                    {insight.description}
                  </p>
                </div>
              ))}
            </div>
          </div>}

          {/* ===== PREVISÕES POR ÁREA ===== */}
          {guidance !== null && <div className="dashboard-section">
            <h3 className="dashboard-section-title">{texts.forecastByArea}</h3>
            <div className="dashboard-areas-grid" aria-busy={guidance === undefined}>
              {areas.map((area) => (
                <div
                  key={area.id}
                  className="dashboard-area-card"
                  onClick={() => onViewInterpretation(area.id)}
                >
                  <div className="dashboard-area-header">
                    <div className="dashboard-area-header-left">
                      {/* Ícone com fundo contrastante - mantém cor original */}
                      <div className="dashboard-area-icon-container">
                        <area.icon size={20} style={{ color: area.accentColor }} />
                      </div>
                      <h4 className="dashboard-area-title">
                        {area.title}
                      </h4>
                    </div>
                    <div className="dashboard-area-intensity">
                      <span className="dashboard-area-intensity-label">
                        {texts.intensity}
                      </span>
                      <p 
                        className="dashboard-area-intensity-value"
                        style={{ color: area.accentColor }}
                      >
                        {dash ? `${area.intensity}/10` : '—'}
                      </p>
                    </div>
                  </div>
                  <p className="dashboard-area-description">
                    {area.description}
                  </p>
                  {/* Barra de progresso melhorada */}
                  <div className="dashboard-area-progress">
                    <div
                      className={`dashboard-area-progress-bar ${area.color}`}
                      style={{ width: `${area.intensity * 10}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </div>}

          {/* ===== GRID INFERIOR: POSIÇÕES PLANETÁRIAS + COMPATIBILIDADE ===== */}
          <div className="dashboard-bottom-grid">
            {/* Posições Planetárias */}
            {guidance !== null && <div className="dashboard-bottom-card">
              <h3 className="dashboard-bottom-card-title">{texts.planetaryPositions}</h3>
              <div className="dashboard-planetary-list">
                {guidance === undefined && <p className="dashboard-planetary-sign">Carregando…</p>}
                {planetaryPositions.map((position, i) => (
                  <div key={i} className="dashboard-planetary-item">
                    <div className="dashboard-planetary-icon-container">
                      <position.icon size={24} className="text-primary" />
                    </div>
                    <div className="dashboard-planetary-info">
                      <p className="dashboard-planetary-name">{position.planet}</p>
                      <p className="dashboard-planetary-sign">{t('planets', 'in')} {position.sign}</p>
                    </div>
                    <span className={`dashboard-planetary-status ${position.status === t('planets', 'retrograde') ? 'dashboard-planetary-status-retrograde' : 'dashboard-planetary-status-direct'}`}>
                      {position.status}
                    </span>
                  </div>
                ))}
              </div>

              {/* Alerta Mercúrio Retrógrado (só quando o cálculo diz que está retrógrado) */}
              {mercuryRetrograde && (
              <div className="dashboard-planetary-alert">
                <UIIcons.AlertCircle size={20} className="dashboard-planetary-alert-icon" />
                <p className="dashboard-planetary-alert-text">
                      {texts.mercuryRetrograde}
                    </p>
              </div>
              )}
            </div>}

            {/* Agenda de Melhores Momentos */}
            <div className="dashboard-bottom-card">
              <BestTimingSection userData={userData} />
            </div>
          </div>

          {/* Footer */}
          <footer className="dashboard-footer">
            <p>{texts.footer}</p>
          </footer>
          </>
          )}
        </main>
      </div>

      {/* Abas no rodapé (só celular): atalhos para as seções principais e «Menu» abre a barra lateral completa */}
      <MobileBottomNav
        items={bottomNavItems}
        activeId={activeSection}
        onSelect={(id) => { setActiveSection(id); setIsSidebarOpen(false); window.scrollTo({ top: 0 }); }}
        onMore={() => setIsSidebarOpen(true)}
        moreLabel={language === 'pt' ? 'Menu' : 'Menu'}
      />

      {/* Convites de instalar o app e ativar os avisos (só celular) */}
      <PwaPrompts />

      {/* Modal de Aviso de Inatividade */}
      {showWelcome && <WelcomeTour hasAccess={hasAccess} onFinish={finishWelcome} />}
      <InactivityWarningModal
        isOpen={showInactivityWarning}
        remainingSeconds={warningCountdown}
        onContinue={handleContinueSession}
        onLogout={onLogout}
      />
    </div>
  );
};
