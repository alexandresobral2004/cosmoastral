'use client';

import React, { useState, useCallback, useEffect, useRef } from 'react';
import { AstroButton } from './astro-button';
import { AstroInput } from './astro-input';
import { AstroCard } from './astro-card';
import { UIIcons } from './ui-icons';
import { AuthLoader } from './auth-loader';
import { LocationAutocomplete, LocationSelection } from './location-autocomplete';
import { BirthTimeField } from './birth-time-field';
import { EmailVerificationModal } from './email-verification-modal';
import { useLanguage } from '../i18n';
import { toast } from 'sonner';
import { Chrome } from 'lucide-react';
import { apiService } from '../services/api';
import { track } from '@/lib/analytics';
import '../styles/login-page.css';

interface AuthPortalProps {
  onAuthSuccess: (userData: AuthUserData) => void;
  onNeedsBirthData: (email: string, name?: string, password?: string) => void;
  onGoogleNeedsOnboarding?: (email: string, name: string, googleId: string) => void;
}

export interface AuthUserData {
  email: string;
  name?: string;
  hasCompletedOnboarding: boolean;
}

type AuthMode = 'signup' | 'login';

export const AuthPortal = ({ onAuthSuccess, onNeedsBirthData, onGoogleNeedsOnboarding }: AuthPortalProps) => {
  const { t, language } = useLanguage();
  const [mode, setMode] = useState<AuthMode>('login'); // Começa no login
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [birthDate, setBirthDate] = useState('');
  const [birthTime, setBirthTime] = useState('');
  const [birthTimeUnknown, setBirthTimeUnknown] = useState(false);
  const [birthCity, setBirthCity] = useState('');
  const [birthLocation, setBirthLocation] = useState<LocationSelection | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errors, setErrors] = useState<{email?: string; password?: string; confirmPassword?: string; fullName?: string; birthDate?: string; birthTime?: string; birthCity?: string}>({});
  const [showVerificationModal, setShowVerificationModal] = useState(false);
  const [verificationEmail, setVerificationEmail] = useState('');

  // ===== FORMATAÇÃO DE DATA (DD/MM/AAAA) =====
  const formatBirthDate = useCallback((value: string) => {
    // Remove tudo que não é número
    let cleaned = value.replace(/\D/g, '');
    
    // Limita a 8 dígitos (DDMMAAAA)
    cleaned = cleaned.substring(0, 8);
    
    // Aplica a máscara DD/MM/AAAA
    if (cleaned.length >= 5) {
      return `${cleaned.substring(0, 2)}/${cleaned.substring(2, 4)}/${cleaned.substring(4)}`;
    } else if (cleaned.length >= 3) {
      return `${cleaned.substring(0, 2)}/${cleaned.substring(2)}`;
    } else if (cleaned.length >= 1) {
      return cleaned;
    }
    return '';
  }, []);

  const handleBirthDateChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const formatted = formatBirthDate(e.target.value);
    setBirthDate(formatted);
    
    // Validar data
    if (formatted.length === 10) {
      const [day, month, year] = formatted.split('/').map(Number);
      const date = new Date(year, month - 1, day);
      const isValid = date.getDate() === day && 
                     date.getMonth() === month - 1 && 
                     date.getFullYear() === year &&
                     year >= 1900 && year <= new Date().getFullYear();
      
      if (!isValid) {
        setErrors(prev => ({ ...prev, birthDate: language === 'pt' ? 'Data inválida' : 'Invalid date' }));
      } else {
        setErrors(prev => ({ ...prev, birthDate: undefined }));
      }
    } else {
      setErrors(prev => ({ ...prev, birthDate: undefined }));
    }
  }, [formatBirthDate, language]);

  // ===== HANDLER PARA SELEÇÃO DE CIDADE =====
  const handleLocationSelect = useCallback((selection: LocationSelection) => {
    setBirthLocation(selection);
    // Usar o nome curto (cidade, estado, país) em vez do nome completo
    setBirthCity(selection.shortName || selection.displayName);
    setErrors(prev => ({ ...prev, birthCity: undefined }));
  }, []);

  // Simulação de banco de dados de usuários
  const mockDatabase = [
    { email: 'joao@exemplo.com', password: '123456', hasCompletedOnboarding: true, name: 'João Silva' },
    { email: 'maria@exemplo.com', password: '123456', hasCompletedOnboarding: false, name: 'Maria Santos' },
  ];

  // ===== VALIDAÇÃO DE E-MAIL =====
  const validateEmail = useCallback((email: string): { valid: boolean; message?: string } => {
    if (!email.trim()) {
      return { valid: false, message: language === 'pt' ? 'E-mail é obrigatório' : 'Email is required' };
    }
    
    // Regex mais completa para validação de e-mail
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    
    if (!emailRegex.test(email)) {
      return { valid: false, message: language === 'pt' ? 'E-mail inválido. Ex: nome@dominio.com' : 'Invalid email. Ex: name@domain.com' };
    }
    
    // Verificar domínios comuns mal digitados
    const commonMistakes: Record<string, string> = {
      'gmial.com': 'gmail.com',
      'gmal.com': 'gmail.com',
      'gamil.com': 'gmail.com',
      'hotnail.com': 'hotmail.com',
      'hotmal.com': 'hotmail.com',
      'outloo.com': 'outlook.com',
      'yahooo.com': 'yahoo.com',
    };
    
    const domain = email.split('@')[1]?.toLowerCase();
    if (domain && commonMistakes[domain]) {
      return { 
        valid: false, 
        message: language === 'pt' 
          ? `Você quis dizer @${commonMistakes[domain]}?` 
          : `Did you mean @${commonMistakes[domain]}?` 
      };
    }
    
    return { valid: true };
  }, [language]);

  // ===== VALIDAÇÃO DE SENHA =====
  const validatePassword = useCallback((password: string): { valid: boolean; message?: string } => {
    if (!password) {
      return { valid: false, message: language === 'pt' ? 'Senha é obrigatória' : 'Password is required' };
    }
    if (password.length < 6) {
      return { valid: false, message: language === 'pt' ? 'Mínimo de 6 caracteres' : 'Minimum 6 characters' };
    }
    return { valid: true };
  }, [language]);

  // ===== VALIDAÇÃO DE DATA =====
  const validateBirthDate = useCallback((date: string): { valid: boolean; message?: string } => {
    if (!date || date.length !== 10) {
      return { valid: false, message: language === 'pt' ? 'Data inválida (DD/MM/AAAA)' : 'Invalid date (DD/MM/YYYY)' };
    }
    
    const [day, month, year] = date.split('/').map(Number);
    const dateObj = new Date(year, month - 1, day);
    const isValid = dateObj.getDate() === day && 
                   dateObj.getMonth() === month - 1 && 
                   dateObj.getFullYear() === year &&
                   year >= 1900 && year <= new Date().getFullYear();
    
    if (!isValid) {
      return { valid: false, message: language === 'pt' ? 'Data inválida' : 'Invalid date' };
    }
    
    return { valid: true };
  }, [language]);

  // ===== VALIDAÇÃO DE HORA =====
  const validateBirthTime = useCallback((time: string): { valid: boolean; message?: string } => {
    if (!time || time.length !== 5) {
      return { valid: false, message: language === 'pt' ? 'Hora inválida (HH:MM)' : 'Invalid time (HH:MM)' };
    }
    
    const [hours, minutes] = time.split(':').map(Number);
    const isValid = hours >= 0 && hours <= 23 && minutes >= 0 && minutes <= 59;
    
    if (!isValid) {
      return { valid: false, message: language === 'pt' ? 'Hora inválida' : 'Invalid time' };
    }
    
    return { valid: true };
  }, [language]);

  const handleEmailSignup = async () => {
    setErrors({});
    const newErrors: typeof errors = {};
    
    // Validação de Nome
    if (!fullName.trim()) {
      newErrors.fullName = language === 'pt' ? 'Nome é obrigatório' : 'Name is required';
    }
    
    // Validação de Data de Nascimento
    const dateValidation = validateBirthDate(birthDate);
    if (!dateValidation.valid) {
      newErrors.birthDate = dateValidation.message;
    }
    
    // Validação de Hora de Nascimento
    const timeValidation = validateBirthTime(birthTime);
    if (!timeValidation.valid) {
      newErrors.birthTime = timeValidation.message;
    }
    
    // Validação de Cidade de Nascimento
    if (!birthCity.trim()) {
      newErrors.birthCity = language === 'pt' ? 'Selecione uma cidade' : 'Select a city';
    }
    
    // Validação de Localização (precisa ter selecionado uma cidade do autocomplete)
    if (!birthLocation) {
      newErrors.birthCity = language === 'pt' ? 'Selecione uma cidade da lista' : 'Select a city from the list';
    }
    
    // Validação de E-mail
    const emailValidation = validateEmail(email);
    if (!emailValidation.valid) {
      newErrors.email = emailValidation.message;
    }
    
    // Validação de Senha
    const passwordValidation = validatePassword(password);
    if (!passwordValidation.valid) {
      newErrors.password = passwordValidation.message;
    }
    
    // Validação de Confirmação de Senha
    if (!confirmPassword) {
      newErrors.confirmPassword = language === 'pt' ? 'Confirme sua senha' : 'Confirm your password';
    } else if (password !== confirmPassword) {
      newErrors.confirmPassword = language === 'pt' ? 'As senhas não coincidem' : 'Passwords do not match';
    }
    
    // Se houver erros, exibir e parar
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      const errorCount = Object.keys(newErrors).length;
      toast.error(
        language === 'pt' ? 'Verifique os campos' : 'Check the fields',
        {
          description: language === 'pt' 
            ? `${errorCount} campo(s) com erro(s)`
            : `${errorCount} field(s) with error(s)`,
          duration: 3000
        }
      );
      return;
    }

    setIsLoading(true);

    try {
      // Converter data DD/MM/AAAA para Date
      const [day, month, year] = birthDate.split('/').map(Number);
      const birthDateObj = new Date(year, month - 1, day);

      // Preparar dados para registro
      const registerData = {
        email,
        password,
        name: fullName,
        birth_data: {
          name: fullName,
          birth_date: birthDateObj.toISOString(),
          birth_time: birthTime,
          birth_place: birthCity,
          latitude: birthLocation!.lat,
          longitude: birthLocation!.lon,
        },
      };

      console.log('[AUTH] Registrando usuário diretamente...', { email, name: fullName });

      // Registrar no backend
      const response = await apiService.registerUser(registerData);
      track('cadastro_criado');

      // Verificar se precisa verificação de email
      if (response && 'requires_verification' in response && response.requires_verification) {
        setVerificationEmail(email);
        setShowVerificationModal(true);
        toast.success(
          language === 'pt' ? 'Email de verificação enviado!' : 'Verification email sent!',
          {
            description: language === 'pt' 
              ? 'Verifique seu email e digite o código' 
              : 'Check your email and enter the code',
            duration: 5000
          }
        );
        return; // Não continuar para o dashboard ainda
      }

      // Se não precisa verificação (caso antigo), continuar normalmente
      toast.success(
        language === 'pt' ? 'Cadastro realizado com sucesso!' : 'Registration successful!',
        {
          description: language === 'pt' 
            ? 'Bem-vindo ao CosmoAstral!' 
            : 'Welcome to CosmoAstral!',
          duration: 3000
        }
      );

      // Ir direto para o dashboard (já está autenticado após registro)
      onAuthSuccess({
        email,
        name: fullName,
        hasCompletedOnboarding: true
      });

    } catch (error: unknown) {
      console.error('[AUTH] Erro ao registrar:', error);
      const errorMessage = error instanceof Error ? error.message : 'Erro desconhecido';
      setIsLoading(false);
      
      // Verificar se é erro de e-mail já existente
      if (errorMessage.includes('already registered') || errorMessage.includes('já cadastrado')) {
        toast.error(
          language === 'pt' ? 'Este e-mail já possui uma conta.' : 'This email already has an account.',
          {
            description: language === 'pt' ? 'Tente fazer login.' : 'Try logging in.',
            action: {
              label: t('auth', 'login'),
              onClick: () => setMode('login')
            },
            duration: 5000
          }
        );
      } else {
        toast.error(
          language === 'pt' ? 'Erro ao cadastrar' : 'Registration error',
          {
            description: errorMessage,
            duration: 5000
          }
        );
      }
    } finally {
      setIsLoading(false);
    }
  };

  // Função para verificar código de email
  const handleVerifyEmail = async (code: string) => {
    try {
      const response = await apiService.verifyEmail(verificationEmail, code);
      
      toast.success(
        language === 'pt' ? 'Email verificado com sucesso!' : 'Email verified successfully!',
        {
          description: language === 'pt' 
            ? 'Bem-vindo ao CosmoAstral!' 
            : 'Welcome to CosmoAstral!',
          duration: 3000
        }
      );

      setShowVerificationModal(false);
      
      // Buscar dados do usuário e ir para o dashboard
      const userData = await apiService.getCurrentUser();
      const birthChart = await apiService.getUserBirthChart();
      
      if (birthChart) {
        onAuthSuccess({
          email: verificationEmail,
          name: userData?.name,
          hasCompletedOnboarding: true
        });
      } else {
        onNeedsBirthData(verificationEmail, userData?.name);
      }
    } catch (error: unknown) {
      const errorMessage = error instanceof Error ? error.message : 'Erro desconhecido';
      toast.error(
        language === 'pt' ? 'Código inválido' : 'Invalid code',
        {
          description: errorMessage.includes('tentativas')
            ? (language === 'pt' ? 'Muitas tentativas erradas. Peça um novo código.' : 'Too many wrong attempts. Request a new code.')
            : errorMessage.includes('expirado') || errorMessage.includes('expired')
            ? (language === 'pt' ? 'Código expirado. Solicite um novo.' : 'Code expired. Request a new one.')
            : (language === 'pt' ? 'Verifique o código e tente novamente.' : 'Check the code and try again.'),
          duration: 5000
        }
      );
      throw error;
    }
  };

  // Função para reenviar código
  const handleResendCode = async () => {
    try {
      await apiService.resendVerificationCode(verificationEmail);
      toast.success(
        language === 'pt' ? 'Código reenviado!' : 'Code resent!',
        {
          description: language === 'pt'
            ? 'Verifique seu email novamente'
            : 'Check your email again',
        }
      );
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Erro desconhecido';
      toast.error(
        language === 'pt' ? 'Erro ao reenviar código' : 'Error resending code',
        {
          description: errorMessage,
        }
      );
      throw error;
    }
  };

  const handleLogin = async () => {
    setErrors({});
    const newErrors: typeof errors = {};
    
    // Validação de E-mail
    const emailValidation = validateEmail(email);
    if (!emailValidation.valid) {
      newErrors.email = emailValidation.message;
    }
    
    // Validação de Senha
    if (!password) {
      newErrors.password = language === 'pt' ? 'Digite sua senha' : 'Enter your password';
    }
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setIsLoading(true);

    try {
      // Fazer login no backend
      await apiService.loginUser(email, password);
      track('login');
      
      // Buscar dados do usuário
      const userData = await apiService.getCurrentUser();
      const birthChart = await apiService.getUserBirthChart();
      
      setIsLoading(false);
      
      if (birthChart) {
        // Usuário tem mapa astral completo
        toast.success(
          language === 'pt' ? 'Bem-vindo de volta!' : 'Welcome back!', 
          {
            description: language === 'pt' 
              ? `Olá, ${userData?.name || email}! Acessando seu mapa astral...`
              : `Hi, ${userData?.name || email}! Accessing your birth chart...`,
            duration: 2000
          }
        );
        setTimeout(() => {
          onAuthSuccess({
            email: email,
            name: userData?.name,
            hasCompletedOnboarding: true
          });
        }, 500);
      } else {
        // Usuário existe mas não completou onboarding
        toast.info(
          language === 'pt' ? 'Complete seu cadastro' : 'Complete your registration', 
          {
            description: language === 'pt' 
              ? 'Precisamos de algumas informações para criar seu mapa astral.'
              : 'We need some information to create your birth chart.',
            duration: 3000
          }
        );
        setTimeout(() => {
          onNeedsBirthData(email, userData?.name);
        }, 500);
      }
    } catch (error: unknown) {
      setIsLoading(false);
      const errorMessage = error instanceof Error ? error.message : '';
      
      // O backend responde com mensagem única para e-mail inexistente e senha errada
      // (evita enumerar contas); por isso não distinguimos os dois casos aqui.
      if (errorMessage.toLowerCase().includes('incorret') ||
          errorMessage.toLowerCase().includes('incorrect') ||
          errorMessage.toLowerCase().includes('invalid') ||
          errorMessage.toLowerCase().includes('senha') ||
          errorMessage.toLowerCase().includes('password')) {
        // Senha incorreta
        toast.error(
          language === 'pt' ? 'E-mail ou senha incorretos' : 'Incorrect email or password', 
          {
            description: language === 'pt' 
              ? 'Confira os dados digitados e tente novamente. Ainda não tem conta? Clique em "Criar conta".'
              : 'Check your details and try again. No account yet? Click "Create account".',
        duration: 4000
          }
        );
        setErrors({ password: language === 'pt' ? 'E-mail ou senha incorretos' : 'Incorrect email or password' });
      } else {
        // Erro genérico
        toast.error(
          language === 'pt' ? 'Erro ao fazer login' : 'Login error', 
          {
            description: errorMessage || (language === 'pt' ? 'Verifique suas credenciais.' : 'Check your credentials.'),
            duration: 4000
          }
        );
      }
    }
  };

  // ===== LOGIN COM GOOGLE =====
  // O botão é desenhado pelo Google Identity Services. Se o script não carregar (rede ruim no celular,
  // navegador dentro de outro app), aparece o botão próprio, que tenta carregar de novo.
  const [googleUnavailable, setGoogleUnavailable] = useState(false);
  const isProcessingGoogleLogin = useRef(false);
  // Support Next.js (process.env) and window global (for tests)
  const googleClientId = 
    (typeof window !== 'undefined' && (window as any).__GOOGLE_CLIENT_ID__) ||
    (typeof process !== 'undefined' && process.env?.NEXT_PUBLIC_GOOGLE_CLIENT_ID) ||
    '';
  const googleButtonRef = useRef<HTMLDivElement>(null);
  const [googleScriptAttempt, setGoogleScriptAttempt] = useState(0);

  // Função para lidar com o callback do Google OAuth
  const handleGoogleCallback = useCallback(async (response: any) => {
    if (isProcessingGoogleLogin.current) return;
    isProcessingGoogleLogin.current = true;
    setIsLoading(true);
    
    try {
      const credential = response?.credential;
      if (!credential) {
        throw new Error(language === 'pt' ? 'Credencial do Google não recebida' : 'Google credential not received');
      }

      // Uma chamada só: o backend valida a credencial e devolve quem é o usuário
      const authResponse = await apiService.googleAuth(credential);
      const email = authResponse.email;
      const finalName = authResponse.name || email.split('@')[0];

      setIsLoading(false);

      if (authResponse.needs_onboarding) {
        toast.info(
          language === 'pt' ? 'Conta Google conectada!' : 'Google account connected!',
          {
            description: authResponse.is_new_user
              ? (language === 'pt' ? 'Vamos configurar seu mapa astral.' : "Let's set up your birth chart.")
              : (language === 'pt' ? 'Complete seu cadastro para continuar.' : 'Complete your registration to continue.'),
            duration: 3000
          }
        );

        if (onGoogleNeedsOnboarding) {
          onGoogleNeedsOnboarding(email, finalName, '');
        } else {
          onNeedsBirthData(email, finalName);
        }
      } else {
        toast.success(t('auth', 'loginSuccess'), {
          description: language === 'pt'
            ? `Bem-vindo de volta, ${finalName}!`
            : `Welcome back, ${finalName}!`,
          duration: 2000
        });

        onAuthSuccess({
          email,
          name: finalName,
          hasCompletedOnboarding: true
        });
      }
    } catch (error: any) {
      console.error('[AUTH] Erro na autenticação Google:', error);
      setIsLoading(false);
      toast.error(language === 'pt' ? 'Erro ao conectar com Google' : 'Error connecting with Google', {
        description: error?.message || (language === 'pt'
          ? 'Tente novamente ou use outro método de login.'
          : 'Try again or use another login method.'),
        duration: 5000
      });
    } finally {
      isProcessingGoogleLogin.current = false;
    }
  }, [language, t, onAuthSuccess, onGoogleNeedsOnboarding, onNeedsBirthData]);

  // O Google guarda o callback do initialize: via ref, o botão não é refeito a cada renderização
  const googleCallbackRef = useRef(handleGoogleCallback);
  useEffect(() => {
    googleCallbackRef.current = handleGoogleCallback;
  }, [handleGoogleCallback]);

  // Inicializar Google Identity Services e renderizar botão
  useEffect(() => {
    if (!googleClientId) {
      return;
    }

    let checkInterval: ReturnType<typeof setInterval> | null = null;
    let isInitialized = false;

    const initGoogleAuth = () => {
      // @ts-expect-error google is loaded from script
      const gsi = window.google?.accounts?.id;
      if (isInitialized || !gsi || !googleButtonRef.current) {
        return;
      }
      try {
        googleButtonRef.current.innerHTML = '';
        gsi.initialize({
          client_id: googleClientId,
          callback: (response: any) => googleCallbackRef.current(response),
          auto_select: false,
          cancel_on_tap_outside: true,
          // FedCM: caminho atual do Google no Chrome do Android, sem depender de cookies de terceiros
          use_fedcm_for_prompt: true,
        });

        // O Google aceita de 200 a 400 px; no celular o contêiner pode medir 0 antes do layout
        const measured = googleButtonRef.current.getBoundingClientRect().width;
        const fallback = typeof window !== 'undefined' ? window.innerWidth - 64 : 320;
        const buttonWidth = Math.max(200, Math.min(400, Math.floor(measured || fallback)));

        gsi.renderButton(googleButtonRef.current, {
          type: 'standard',
          theme: 'outline',
          size: 'large',
          text: 'signin_with',
          width: buttonWidth,
        });

        isInitialized = true;
        setGoogleUnavailable(false);
        if (checkInterval) {
          clearInterval(checkInterval);
          checkInterval = null;
        }
      } catch (error: any) {
        console.error('[AUTH] Erro ao inicializar Google Identity Services:', error);
        if (error?.message?.includes('origin')) {
          console.warn(`[AUTH] Adicione ${window.location.origin} em "Authorized JavaScript origins" no Google Cloud Console.`);
        }
        setGoogleUnavailable(true);
      }
    };

    // O script do Google não vem no layout: entra aqui, só na tela de login.
    const GSI_SRC = 'https://accounts.google.com/gsi/client';
    const existing = document.querySelector(`script[src="${GSI_SRC}"]`);
    if (existing && googleScriptAttempt > 0) {
      existing.remove();
    }
    if (!document.querySelector(`script[src="${GSI_SRC}"]`)) {
      const script = document.createElement('script');
      script.src = GSI_SRC;
      script.async = true;
      script.onload = initGoogleAuth;
      script.onerror = () => setGoogleUnavailable(true);
      document.head.appendChild(script);
    }

    initGoogleAuth();

    if (!isInitialized) {
      let attempts = 0;
      checkInterval = setInterval(() => {
        attempts++;
        initGoogleAuth();
        if (!isInitialized && attempts >= 80) { // 8 s
          if (checkInterval) clearInterval(checkInterval);
          checkInterval = null;
          setGoogleUnavailable(true);
        }
      }, 100);
    }

    return () => {
      if (checkInterval) {
        clearInterval(checkInterval);
      }
      if (googleButtonRef.current) {
        googleButtonRef.current.innerHTML = '';
      }
    };
  }, [googleClientId, googleScriptAttempt]);

  // Botão próprio: só aparece sem client ID ou quando o script do Google não carregou
  const handleGoogleLogin = () => {
    if (!googleClientId) {
      toast.error(language === 'pt' ? 'Login com Google indisponível' : 'Google sign-in unavailable', {
        description: language === 'pt' ? 'Use e-mail e senha por enquanto.' : 'Use email and password for now.',
      });
      return;
    }
    toast.info(language === 'pt' ? 'Carregando o Google...' : 'Loading Google...', {
      description: language === 'pt' ? 'Se não aparecer, confira sua conexão.' : 'If nothing shows up, check your connection.',
      duration: 2500,
    });
    setGoogleScriptAttempt((n) => n + 1);
  };

  const handleForgotPassword = () => {
    if (!email || !validateEmail(email)) {
      toast.error(
        language === 'pt' ? 'Digite seu e-mail primeiro' : 'Enter your email first', 
        {
          description: language === 'pt' 
            ? 'Informe o e-mail para recuperar sua senha.'
            : 'Enter your email to recover your password.',
          duration: 3000
        }
      );
      return;
    }
    
    toast.success(
      language === 'pt' ? 'E-mail de recuperação enviado!' : 'Recovery email sent!', 
      {
        description: language === 'pt' 
          ? 'Verifique sua caixa de entrada.'
          : 'Check your inbox.',
        duration: 4000
      }
    );
  };

  if (isLoading) {
    return <AuthLoader />;
  }

  const passwordsMatch = password && confirmPassword && password === confirmPassword;

  // Textos traduzidos
  const texts = {
    title: language === 'pt' ? 'CosmoAstral' : 'Cosmic Insight',
    subtitle: language === 'pt' ? 'Desbloqueie os mistérios das suas estrelas' : 'Unlock the mysteries of your stars',
    createAccount: language === 'pt' ? 'Criar Conta' : 'Create Account',
    welcomeBack: language === 'pt' ? 'Bem-vindo de Volta' : 'Welcome Back',
    beginJourney: language === 'pt' ? 'Comece sua jornada espiritual hoje' : 'Begin your spiritual journey today',
    signInAccess: language === 'pt' ? 'Entre para acessar seu painel personalizado' : 'Sign in to access your personalized dashboard',
    fullName: language === 'pt' ? 'Nome Completo' : 'Full Name',
    birthDate: language === 'pt' ? 'dd/mm/aaaa' : 'mm/dd/yyyy',
    birthTime: '--:--',
    cityOfBirth: language === 'pt' ? 'Cidade de Nascimento' : 'City of Birth',
    emailAddress: language === 'pt' ? 'Endereço de E-mail' : 'Email Address',
    passwordLabel: language === 'pt' ? 'Senha' : 'Password',
    confirmPassword: language === 'pt' ? 'Confirmar Senha' : 'Confirm Password',
    minChars: language === 'pt' ? 'Mínimo 6 caracteres' : 'Minimum 6 characters',
    reenterPassword: language === 'pt' ? 'Digite novamente sua senha' : 'Re-enter your password',
    forgotPassword: language === 'pt' ? 'Esqueceu a senha?' : 'Forgot password?',
    signUp: language === 'pt' ? 'Cadastrar' : 'Sign Up',
    signIn: language === 'pt' ? 'Entrar' : 'Sign In',
    orContinueWith: language === 'pt' ? 'OU CONTINUE COM' : 'OR CONTINUE WITH',
    alreadyHaveAccount: language === 'pt' ? 'Já tem uma conta?' : 'Already have an account?',
    dontHaveAccount: language === 'pt' ? 'Não tem uma conta?' : "Don't have an account?",
    demoMode: language === 'pt' ? 'Modo Demo' : 'Demo Mode',
    tryLoggingIn: language === 'pt' ? 'Tente fazer login com uma dessas contas:' : 'Try logging in with any of these accounts:',
  };

  return (
    <>

    {/* Container principal - CSS puro */}
    <div className="login-page-container">
      {/* Container centralizado - Figma: width 512px, gap 32px */}
      <div className="login-content-wrapper">
        {/* Logo e Título - FORA do card como no Figma */}
        <div className="login-header">
          {/* Logo - Figma: 61.85x61.85px, background #6E1AE6, border-radius 16px */}
          <div className="login-logo-wrapper">
            <div className="login-logo">
              <UIIcons.Star className="text-white" size={35} />
            </div>
          </div>
          {/* Título - Figma: Tinos, 36px, bold, center, #160F24, line-height 1.11 */}
          <div className="login-title-wrapper">
            <h1 className="login-title">
              {texts.title}
            </h1>
            {/* Subtítulo - Figma: Inter, 18px, center, #635C70, line-height 1.625 */}
            <p className="login-subtitle">
              {texts.subtitle}
            </p>
          </div>
        </div>

        {/* Card Principal - CSS puro */}
        <div className="login-card-figma">
          <div className="login-card-content">
            {/* Título do Card - Figma: gap 8px */}
            <div className="login-card-header">
              {/* Título - Figma: Tinos, 24px, bold, center, #160F24, line-height 1.33 */}
              <h2 className="login-card-title">
                {mode === 'signup' ? texts.createAccount : texts.welcomeBack}
              </h2>
              {/* Subtítulo - Figma: Inter, 14px, center, #635C70, line-height 1.43 */}
              <p className="login-card-subtitle">
                {mode === 'signup' ? texts.beginJourney : texts.signInAccess}
              </p>
            </div>

            {/* Formulário - CSS puro */}
            <div className="login-form-container">
              {/* Nome Completo (apenas no signup) */}
              {mode === 'signup' && (
                <div className="login-form-field">
                  <AstroInput
                    label={texts.fullName}
                    type="text"
                    placeholder={texts.fullName}
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    error={errors.fullName}
                  />
                </div>
              )}

              {/* Data e Hora de Nascimento (apenas no signup) */}
              {mode === 'signup' && (
                <div className="login-form-field-grid">
                  <div className="login-form-field-item">
                    <AstroInput
                      label={language === 'pt' ? 'Data de Nascimento' : 'Birth Date'}
                      type="text"
                      placeholder={texts.birthDate}
                      value={birthDate}
                      onChange={handleBirthDateChange}
                      error={errors.birthDate}
                      maxLength={10}
                      inputMode="numeric"
                    />
                    {birthDate && birthDate.length === 10 && !errors.birthDate && (
                      <div className="login-validation-message">
                        <UIIcons.CheckCircle size={12} />
                        <span>{language === 'pt' ? 'Data válida' : 'Valid date'}</span>
                      </div>
                    )}
                  </div>
                  <div className="login-form-field-item">
                    <BirthTimeField
                      value={birthTime}
                      onChange={(value) => {
                        setBirthTime(value);
                        setErrors(prev => ({ ...prev, birthTime: undefined }));
                      }}
                      unknown={birthTimeUnknown}
                      onUnknownChange={setBirthTimeUnknown}
                      error={errors.birthTime}
                    />
                  </div>
                </div>
              )}

              {/* Cidade de Nascimento com Autocomplete (apenas no signup) */}
              {mode === 'signup' && (
                <div className="login-city-field">
                  <label className="login-city-label">
                    {texts.cityOfBirth}
                  </label>
                  <LocationAutocomplete
                    placeholder={language === 'pt' ? 'Digite o nome da cidade...' : 'Type the city name...'}
                    value={birthCity}
                    onChange={(value) => {
                      setBirthCity(value);
                      if (!value.trim()) {
                        setBirthLocation(null);
                      }
                    }}
                    onSelect={handleLocationSelect}
                    error={errors.birthCity}
                  />
                  {birthLocation && (
                    <div className="login-validation-message">
                      <UIIcons.MapPin size={12} />
                      <span>{language === 'pt' ? 'Localização selecionada' : 'Location selected'}</span>
                    </div>
                  )}
                </div>
              )}

              {/* E-mail */}
              <div className="login-form-field">
                <AstroInput
                  label={texts.emailAddress}
                  type="email"
                  placeholder={language === 'pt' ? 'seu@email.com' : 'you@email.com'}
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  error={errors.email}
                />
              </div>

              {/* Senha */}
              <div className="login-form-field">
                <div className="login-password-wrapper">
                  <AstroInput
                    label={texts.passwordLabel}
                    type={showPassword ? 'text' : 'password'}
                    placeholder={mode === 'signup' ? texts.minChars : '••••••'}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    error={errors.password}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="login-password-toggle"
                  >
                    {showPassword ? <UIIcons.EyeOff size={18} /> : <UIIcons.Eye size={18} />}
                  </button>
                </div>
              </div>

              {/* Confirmar Senha (apenas no signup) */}
              {mode === 'signup' && (
                <div className="login-form-field">
                  <div className="login-password-wrapper">
                    <AstroInput
                      label={texts.confirmPassword}
                      type={showConfirmPassword ? 'text' : 'password'}
                      placeholder={texts.reenterPassword}
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      error={errors.confirmPassword}
                      className={confirmPassword && (passwordsMatch ? 'border-green-500' : 'border-destructive')}
                    />
                    <button
                      type="button"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      className="login-password-toggle"
                    >
                      {showConfirmPassword ? <UIIcons.EyeOff size={18} /> : <UIIcons.Eye size={18} />}
                    </button>
                    {confirmPassword && passwordsMatch && (
                      <UIIcons.CheckCircle className="login-password-check" size={18} />
                    )}
                  </div>
                </div>
              )}

              {/* Esqueceu senha (apenas no login) */}
              {mode === 'login' && (
                <div className="login-forgot-password">
                  <button
                    onClick={handleForgotPassword}
                    className="login-forgot-password-button"
                  >
                    {texts.forgotPassword}
                  </button>
                </div>
              )}

              {/* Botão Principal - CSS puro */}
              <button
                onClick={mode === 'signup' ? handleEmailSignup : handleLogin}
                disabled={
                  isLoading ||
                  !email || 
                  !password || 
                  (mode === 'signup' && (!confirmPassword || !fullName || !birthDate || !birthTime || !birthCity))
                }
                className="login-button-figma"
              >
                {mode === 'signup' ? texts.signUp : texts.signIn}
                <UIIcons.ArrowRight size={16} />
              </button>

              {/* Divisor - CSS puro */}
              <div className="login-divider">
                <div className="login-divider-line"></div>
                <div className="login-divider-wrapper">
                  <span className="login-divider-text">
                    {texts.orContinueWith}
                  </span>
                </div>
              </div>

              {/* Login Social - CSS puro */}
              {/* Botão do Google - renderizado pelo Google Identity Services se disponível, senão usa botão customizado */}
              {googleClientId && (
                <div
                  ref={googleButtonRef}
                  className="login-google-button-container"
                  style={googleUnavailable ? { display: 'none' } : undefined}
                />
              )}
              {(!googleClientId || googleUnavailable) && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    handleGoogleLogin();
                  }}
                  disabled={isLoading}
                  className="login-google-button"
                >
                  <Chrome size={16} className="login-google-icon" />
                  <span>Google</span>
                </button>
              )}
            </div>

            {/* Footer com microcopy - CSS puro */}
            <div className="login-footer">
              {mode === 'signup' ? (
                <p className="login-footer-text">
                  {texts.alreadyHaveAccount}{' '}
                  <button 
                    onClick={() => setMode('login')} 
                    className="login-footer-link"
                  >
                    {texts.signIn}
                  </button>
                </p>
              ) : (
                <p className="login-footer-text">
                  {texts.dontHaveAccount}{' '}
                  <button 
                    onClick={() => setMode('signup')} 
                    className="login-footer-link"
                  >
                    {texts.signUp}
                  </button>
                </p>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Modal de Verificação de Email */}
      <EmailVerificationModal
        isOpen={showVerificationModal}
        email={verificationEmail}
        onVerify={handleVerifyEmail}
        onResend={handleResendCode}
        onCancel={() => {
          setShowVerificationModal(false);
          setVerificationEmail('');
        }}
      />
    </div>
    </>
  );
};
