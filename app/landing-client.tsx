'use client';

import { useRouter } from 'next/navigation';
import { LandingPage } from '@/components/landing-page';
import type { Sky } from '@/lib/sky-today';

export function LandingPageClient({ sky }: { sky: Sky | null }) {
  const router = useRouter();

  const handleEnter = () => {
    router.push('/login');
  };

  const handleGetStarted = () => {
    router.push('/login');
  };

  return (
    <LandingPage
      onEnter={handleEnter}
      onGetStarted={handleGetStarted}
      sky={sky}
    />
  );
}
