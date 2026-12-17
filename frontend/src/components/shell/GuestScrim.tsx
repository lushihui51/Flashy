import {
  useEffect,
  useEffectEvent,
  useLayoutEffect,
  type ReactNode,
  type RefObject,
} from 'react';
import Scrim from 'src/components/ui/Scrim';

type GuestScrimProps = {
  open: boolean;
  /** Called on a pointerdown anywhere in the document and on a keydown of Escape, Enter or Space that is not a key held down; the caller closes it as well when the address changes. */
  onClose: () => void;
  /** The guest's banner, left lit. */
  banner: RefObject<HTMLElement | null>;
  /** "Log in" in the top bar, left lit. */
  logIn: RefObject<HTMLElement | null>;
};

/** The screen dimmed for a guest: while open, the whole screen dimmed but for the guest's
 * banner and "Log in", with nothing else drawn and no focus moved. A press on the dimming reaches
 * nothing beneath it, and a press on a lit element reaches that element, over an open sheet too.
 * Enter or Space reaches the focused element only on "Log in", and Enter or Space held down reaches
 * nothing and leaves the screen dimmed. */
export default function GuestScrim({ open, onClose, banner, logIn }: GuestScrimProps): ReactNode {
  const close = useEffectEvent(onClose);

  useEffect(() => {
    if (!open) return;
    const onPointerDown = () => close();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        close();
        return;
      }
      if (event.key !== 'Enter' && event.key !== ' ') return;
      // Focus stays on the control the guest pressed, so either key would press it again and dim
      // the screen once more; held down, it would bring the screen back and dim it by turns. On
      // "Log in" the key goes on to open the log-in dialog. (ADR 153)
      if (event.repeat) {
        event.preventDefault();
        return;
      }
      const onLogIn = event.target instanceof Node && logIn.current?.contains(event.target);
      if (!onLogIn) event.preventDefault();
      close();
    };
    // On the document, so a press inside a hole, which never reaches the scrim, closes the screen
    // as a press on the dimming does. A press is never prevented or stopped, so a press on
    // "Log in" goes on to open the log-in dialog, and neither is Escape, which an open sheet hears
    // first and leaves to this screen.
    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [open, logIn]);

  // Beneath a sheet, a modal dialog, neither lit element would take a press.
  useLayoutEffect(() => {
    if (!open) return;
    const lit = [banner.current, logIn.current].filter((element) => element !== null);
    const before = lit.map((element) => element.style.pointerEvents);
    for (const element of lit) element.style.pointerEvents = 'auto';
    return () => lit.forEach((element, i) => (element.style.pointerEvents = before[i]!));
  }, [open, banner, logIn]);

  if (!open) return null;
  return <Scrim lit={[banner, logIn]} />;
}
