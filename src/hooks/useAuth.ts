'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { apiService, AUTH_MODE, isAuthError } from '@/services/api';
import type { OnboardingData } from '@/components/onboarding';
import type { GoogleOnboardingData } from '@/components/google-onboarding';
import type { AuthUserData } from '@/components/auth-portal';

interface GoogleUserData {
  email: string;
  name: string;
  googleId: string;
}

/** Repete a chamada em falha de rede ou do servidor (não em 401/403), com espera crescente. */
async function withRetry<T>(fn: () => Promise<T>, attempts = 3): Promise<T> {
  for (let i = 1; ; i++) {
    try {
      return await fn();
    } catch (error) {
      if (i >= attempts || isAuthError(error)) throw error;
      await new Promise((resolve) => setTimeout(resolve, 800 * i));
    }
  }
}

export function useAuth() {
  const router = useRouter();
  const [userData, setUserData] = useState<OnboardingData | null>(null);
  const [authData, setAuthData] = useState<AuthUserData | null>(null);
  const [googleData, setGoogleData] = useState<GoogleUserData | null>(null);
  const [selectedTopic, setSelectedTopic] = useState<string>('');
  const [tempPassword, setTempPassword] = useState<string | null>(null);
  const [isCheckingAuth, setIsCheckingAuth] = useState(true);

  // Verificar autenticação ao carregar
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
        // No modo cookie o token não é legível pelo JS: pergunta direto ao backend
        if (!token && AUTH_MODE !== 'cookie') {
          setIsCheckingAuth(false);
          return;
        }

        // Celular voltando do segundo plano ou API acordando: tenta de novo antes de desistir
        const userInfo = await withRetry(() => apiService.getCurrentUser());
        if (!userInfo) {
          apiService.logout();
          setIsCheckingAuth(false);
          return;
        }

        const birthChart = await withRetry(() => apiService.getUserBirthChart());

        if (birthChart && userInfo) {
          setUserData({
            name: birthChart.name,
            birthDate: new Date(birthChart.birth_date),
            birthTime: birthChart.birth_time,
            birthPlace: birthChart.birth_place,
            email: userInfo.email || '',
            coordinates: {
              latitude: birthChart.latitude,
              longitude: birthChart.longitude,
            },
            sunSign: birthChart.sun_sign,
            sunDegree: birthChart.sun_degree,
            moonSign: birthChart.moon_sign,
            moonDegree: birthChart.moon_degree,
            ascendant: birthChart.ascendant_sign,
            ascendantDegree: birthChart.ascendant_degree,
            mercurySign: birthChart.mercury_sign,
            mercuryDegree: birthChart.mercury_degree,
            venusSign: birthChart.venus_sign,
            venusDegree: birthChart.venus_degree,
            marsSign: birthChart.mars_sign,
            marsDegree: birthChart.mars_degree,
            jupiterSign: birthChart.jupiter_sign,
            jupiterDegree: birthChart.jupiter_degree,
            saturnSign: birthChart.saturn_sign,
            saturnDegree: birthChart.saturn_degree,
            uranusSign: birthChart.uranus_sign,
            uranusDegree: birthChart.uranus_degree,
            neptuneSign: birthChart.neptune_sign,
            neptuneDegree: birthChart.neptune_degree,
            plutoSign: birthChart.pluto_sign,
            plutoDegree: birthChart.pluto_degree,
            midheavenSign: birthChart.midheaven_sign,
            midheavenDegree: birthChart.midheaven_degree,
            northNodeSign: birthChart.north_node_sign,
            northNodeDegree: birthChart.north_node_degree,
            southNodeSign: birthChart.south_node_sign,
            southNodeDegree: birthChart.south_node_degree,
            chironSign: birthChart.chiron_sign,
            chironDegree: birthChart.chiron_degree,
          });
          setAuthData({
            email: userInfo.email || '',
            name: userInfo.name,
            hasCompletedOnboarding: true,
          });
        } else if (userInfo) {
          setAuthData({
            email: userInfo.email || '',
            name: userInfo.name,
            hasCompletedOnboarding: false,
          });
          // Logado, mas sem mapa: a página /onboarding/google abre com um hook novo, sem o estado
          // que o login deixou. Recupera os dados pela sessão para não devolver a pessoa ao login.
          setGoogleData((prev) => prev ?? { email: userInfo.email || '', name: userInfo.name || '', googleId: '' });
        }
      } catch (error) {
        console.error('Erro ao verificar autenticação:', error);
        // Só apaga o login quando o backend diz que a sessão não vale; falha de rede mantém a sessão
        if (isAuthError(error)) {
          apiService.logout();
        }
      } finally {
        setIsCheckingAuth(false);
      }
    };

    checkAuth();
  }, []);

  const handleAuthSuccess = (data: AuthUserData) => {
    setAuthData(data);
    if (data.hasCompletedOnboarding) {
      router.push('/dashboard');
    } else {
      router.push('/onboarding');
    }
  };

  const handleNeedsBirthData = (email: string, name?: string, password?: string) => {
    setAuthData({
      email,
      name: name || '',
      hasCompletedOnboarding: false,
    });
    if (password) {
      setTempPassword(password);
    }
    router.push('/onboarding');
  };

  const handleGoogleNeedsOnboarding = (email: string, name: string, googleId: string) => {
    setGoogleData({ email, name, googleId });
    router.push('/onboarding/google');
  };

  const handleGoogleOnboardingComplete = async (data: GoogleOnboardingData) => {
    try {
      // A conta Google já existe (criada no login): grava só o mapa, com a sessão atual.
      // /register responderia «Email já cadastrado».
      await apiService.completeOnboarding({
        name: data.name,
        birth_date: data.birthDate.toISOString().split('T')[0],
        birth_time: data.birthTime,
        birth_place: data.birthPlace,
        latitude: data.coordinates.latitude,
        longitude: data.coordinates.longitude,
      });

      {
        const userInfo = await apiService.getCurrentUser();
        const birthChart = await apiService.getUserBirthChart();

        if (birthChart && userInfo) {
          setUserData({
            name: birthChart.name,
            birthDate: new Date(birthChart.birth_date),
            birthTime: birthChart.birth_time,
            birthPlace: birthChart.birth_place,
            email: userInfo.email || '',
            coordinates: {
              latitude: birthChart.latitude,
              longitude: birthChart.longitude,
            },
            sunSign: birthChart.sun_sign,
            sunDegree: birthChart.sun_degree,
            moonSign: birthChart.moon_sign,
            moonDegree: birthChart.moon_degree,
            ascendant: birthChart.ascendant_sign,
            ascendantDegree: birthChart.ascendant_degree,
            mercurySign: birthChart.mercury_sign,
            mercuryDegree: birthChart.mercury_degree,
            venusSign: birthChart.venus_sign,
            venusDegree: birthChart.venus_degree,
            marsSign: birthChart.mars_sign,
            marsDegree: birthChart.mars_degree,
            jupiterSign: birthChart.jupiter_sign,
            jupiterDegree: birthChart.jupiter_degree,
            saturnSign: birthChart.saturn_sign,
            saturnDegree: birthChart.saturn_degree,
            uranusSign: birthChart.uranus_sign,
            uranusDegree: birthChart.uranus_degree,
            neptuneSign: birthChart.neptune_sign,
            neptuneDegree: birthChart.neptune_degree,
            plutoSign: birthChart.pluto_sign,
            plutoDegree: birthChart.pluto_degree,
            midheavenSign: birthChart.midheaven_sign,
            midheavenDegree: birthChart.midheaven_degree,
            northNodeSign: birthChart.north_node_sign,
            northNodeDegree: birthChart.north_node_degree,
            southNodeSign: birthChart.south_node_sign,
            southNodeDegree: birthChart.south_node_degree,
            chironSign: birthChart.chiron_sign,
            chironDegree: birthChart.chiron_degree,
          });
          setAuthData({
            email: userInfo.email || '',
            name: userInfo.name,
            hasCompletedOnboarding: true,
          });
          setGoogleData(null);
          router.push('/dashboard');
        }
      }
    } catch (error) {
      console.error('Erro ao completar onboarding Google:', error);
      throw error;
    }
  };

  const handleOnboardingComplete = async (data: OnboardingData) => {
    try {
      if (!data.coordinates) {
        throw new Error('Coordenadas de nascimento ausentes');
      }
      // Conta que já fez login (sessão ativa): só grava o mapa. /register responderia «Email já cadastrado».
      if (apiService.hasSession()) {
        await apiService.completeOnboarding({
          name: data.name,
          birth_date: data.birthDate.toISOString().split('T')[0],
          birth_time: data.birthTime,
          birth_place: data.birthPlace,
          latitude: data.coordinates.latitude,
          longitude: data.coordinates.longitude,
        });
        setUserData(data);
        setAuthData({ email: authData?.email || '', name: data.name, hasCompletedOnboarding: true });
        setTempPassword(null);
        router.push('/dashboard');
        return;
      }
      const response = await apiService.registerUser({
        email: authData?.email || '',
        password: tempPassword || undefined,
        name: data.name,
        birth_data: {
          name: data.name,
          birth_date: data.birthDate.toISOString().split('T')[0],
          birth_time: data.birthTime,
          birth_place: data.birthPlace,
          latitude: data.coordinates.latitude,
          longitude: data.coordinates.longitude,
        },
      });

      if ('access_token' in response && response.access_token) {
        setUserData(data);
        setAuthData({
          email: authData?.email || '',
          name: data.name,
          hasCompletedOnboarding: true,
        });
        setTempPassword(null);
        router.push('/dashboard');
      }
    } catch (error) {
      console.error('Erro ao completar onboarding:', error);
      throw error;
    }
  };

  const handleViewInterpretation = (topicId: string) => {
    setSelectedTopic(topicId);
    router.push(`/interpretation/${topicId}`);
  };

  const handleBackToDashboard = () => {
    router.push('/dashboard');
  };

  const handleLogout = () => {
    apiService.logout();
    setUserData(null);
    setAuthData(null);
    setGoogleData(null);
    setTempPassword(null);
    router.push('/');
  };

  // Logado (a sessão vale) mas sem dados de nascimento: só pode cadastrar o mapa ou sair
  const needsBirthData = !userData && !!authData && !authData.hasCompletedOnboarding;

  return {
    userData,
    authData,
    needsBirthData,
    googleData,
    tempPassword,
    selectedTopic,
    isCheckingAuth,
    handleAuthSuccess,
    handleNeedsBirthData,
    handleGoogleNeedsOnboarding,
    handleGoogleOnboardingComplete,
    handleOnboardingComplete,
    handleViewInterpretation,
    handleBackToDashboard,
    handleLogout,
    setUserData,
  };
}
