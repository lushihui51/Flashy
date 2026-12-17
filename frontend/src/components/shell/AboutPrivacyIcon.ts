/** The mark of the menu's "About & Privacy": a shield holding an "i" with a foot. */
import { createLucideIcon, type LucideIcon } from 'lucide-react';

const AboutPrivacyIcon: LucideIcon = createLucideIcon('about-privacy', [
  [
    'path',
    {
      d: 'M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z',
      key: 'shield',
    },
  ],
  ['path', { d: 'M12 7.5h.01', key: 'dot' }],
  ['path', { d: 'M10.75 11H12v5', key: 'stem' }],
  ['path', { d: 'M10.5 16h3', key: 'foot' }],
]);

export default AboutPrivacyIcon;
