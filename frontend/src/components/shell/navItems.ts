import { Home, Library, Settings, Zap, type LucideIcon } from 'lucide-react';
import AboutPrivacyIcon from 'src/components/shell/AboutPrivacyIcon';

export type NavItem = {
  label: string;
  to: string;
  icon: LucideIcon;
  end?: boolean;
  /** The other addresses at which the item is the open page's. */
  alsoAt?: readonly string[];
};

export const PRACTICE_NAV: NavItem = { label: 'All practices', to: '/practices', icon: Zap };

export const NAV_ITEMS: NavItem[] = [
  { label: 'Home', to: '/', icon: Home, end: true },
  { label: 'Your library', to: '/library', icon: Library },
  PRACTICE_NAV,
];

// Pages about Flashy itself and how it is set up, rather than places a user works in, set apart at
// the side menu's foot.
export const FOOT_NAV_ITEMS: NavItem[] = [
  { label: 'About & Privacy', to: '/about', icon: AboutPrivacyIcon, alsoAt: ['/privacy'] },
  { label: 'Settings', to: '/settings', icon: Settings },
];
