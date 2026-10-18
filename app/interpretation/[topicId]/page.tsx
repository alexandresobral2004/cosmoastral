'use client';

import { useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { InterpretationPage } from '@/components/interpretation-page';
import { useAuth } from '@/hooks/useAuth';

export default function InterpretationRoutePage() {
  const router = useRouter();
  const params = useParams();
  const topicId = params?.topicId as string;
  const { userData, isCheckingAuth, needsBirthData } = useAuth();

  useEffect(() => {
    if (!isCheckingAuth && !userData) {
      router.push(needsBirthData ? '/onboarding/google' : '/login');
    }
  }, [userData, isCheckingAuth, needsBirthData, router]);

  if (isCheckingAuth || !userData) {
    return null;
  }

  return (
    <InterpretationPage
      topicId={topicId || ''}
      onBack={() => router.push('/dashboard')}
    />
  );
}
