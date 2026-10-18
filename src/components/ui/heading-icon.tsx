import type { ComponentType, ReactNode } from 'react';
import { PlanetIcons } from '../planet-icons';
import { ZodiacIcons } from '../zodiac-icons';
import { UIIcons } from '../ui-icons';

/**
 * Ícone de um título do texto da IA, escolhido pelo assunto (planeta, signo, casa, número...).
 * As regras valem para o texto já sem acentos e em minúsculas; a primeira que casa vence,
 * então as mais específicas vêm antes.
 */
// Ícones próprios (size: number) e do lucide (size: number | string) não têm um tipo de props comum
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type IconComponent = ComponentType<any>;
type Rule = [RegExp, () => IconComponent | undefined];

// Resolvidos só na hora de desenhar: evita ciclo de importação e aceita grupos de ícones ausentes (mocks de teste)
const ui = (name: string) => () => (UIIcons as Record<string, IconComponent> | undefined)?.[name];
const planet = (name: string) => () => (PlanetIcons as Record<string, IconComponent> | undefined)?.[name];
const zodiac = (name: string) => () => (ZodiacIcons as Record<string, IconComponent> | undefined)?.[name];

const RULES: Rule[] = [
  [/revoluc|retorno solar|solar return/, ui('RefreshCw')],
  [/meio do ceu|medium coeli/, ui('TrendingUp')],
  [/ascendente|ascendant/, ui('Compass')],
  [/nodo|nodulo|node/, ui('Link2')],
  [/quiron|chiron/, ui('Shield')],
  [/\bcasas?\b|\bhouses?\b/, ui('Home')],
  [/\bsol\b|\bsun\b/, planet('Sun')],
  [/\blua\b|\bmoon\b/, planet('Moon')],
  [/mercurio|mercury/, planet('Mercury')],
  [/venus/, planet('Venus')],
  [/\bmarte\b|\bmars\b/, planet('Mars')],
  [/jupiter/, planet('Jupiter')],
  [/saturno|saturn/, planet('Saturn')],
  [/urano|uranus/, planet('Uranus')],
  [/netuno|neptune/, planet('Neptune')],
  [/plutao|pluto/, planet('Pluto')],
  [/aries/, zodiac('Aries')],
  [/touro|taurus/, zodiac('Taurus')],
  [/gemeos|gemini/, zodiac('Gemini')],
  [/cancer/, zodiac('Cancer')],
  [/leao|\bleo\b/, zodiac('Leo')],
  [/virgem|virgo/, zodiac('Virgo')],
  [/libra/, zodiac('Libra')],
  [/escorpiao|scorpio/, zodiac('Scorpio')],
  [/sagitario|sagittarius/, zodiac('Sagittarius')],
  [/capricornio|capricorn/, zodiac('Capricorn')],
  [/aquario|aquarius/, zodiac('Aquarius')],
  [/peixes|pisces/, zodiac('Pisces')],
  [/aspecto|aspect/, ui('Link2')],
  [/temperamento|elemento|fogo|poder|motivacao/, ui('Flame')],
  [/karma|karmic|divida/, ui('Scale')],
  [/triade|triad/, ui('Triangle')],
  [/sintese|orientacao|sinthesis|synthesis|conselho|estrategi/, ui('Target')],
  [/dados|resumo|visao geral/, ui('FileText')],
  [/caminho de vida|life path/, ui('Compass')],
  [/expressao|destino|expression|destiny/, ui('Star')],
  [/alma|desejo|soul|motivacao interior/, ui('Heart')],
  [/personalidade|personality/, ui('User')],
  [/ano pessoal|ciclo|personal year/, ui('Calendar')],
  [/desafio|licao|challenge/, ui('Shield')],
  [/missao|proposito|mission|purpose/, ui('Target')],
  [/relacionamento|amor|love|relationship/, ui('Heart')],
  [/carreira|trabalho|dinheiro|financ|career/, ui('Briefcase')],
  [/saude|corpo|health/, ui('Activity')],
  [/numero|number/, ui('Hash')],
];

const normalize = (text: string): string =>
  text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export function headingIcon(text: string, size = 20): ReactNode {
  const subject = normalize(text);
  const match = RULES.find(([pattern]) => pattern.test(subject));
  const Icon: IconComponent | undefined = (match ? match[1]() : undefined) ?? ui('Sparkles')();
  if (!Icon) return null;
  return (
    <span className="ai-text-heading-icon" aria-hidden="true">
      <Icon size={size} />
    </span>
  );
}
