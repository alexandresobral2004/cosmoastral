import type { Metadata } from 'next';

// Cadastro dos dados de nascimento: etapa de quem já entrou, fora do Google
export const metadata: Metadata = {
  title: 'Seus dados de nascimento',
  robots: { index: false, follow: false },
};

export default function OnboardingLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>;
}
