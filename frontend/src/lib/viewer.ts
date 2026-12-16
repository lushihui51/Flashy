import { createContext, useCallback, useContext, type Context, type RefObject } from 'react';
import { useUser } from '@clerk/react';

export type Viewer = 'loading' | 'guest' | 'user';

/** Who is looking: `loading` until Clerk has loaded, then `guest` while Clerk holds no
 * session and `user` while it holds one. In a development build with `VITE_DEV_AUTH`
 * set, a guest reads as `user`, to match the API's local bypass. */
export function useViewer(): Viewer {
  const { isLoaded, isSignedIn } = useUser();
  if (!isLoaded) return 'loading';
  if (isSignedIn) return 'user';
  // `DEV` is false in a production build, so the switch is never read there.
  return import.meta.env.DEV && import.meta.env.VITE_DEV_AUTH ? 'user' : 'guest';
}

/** Loads Home afresh in the browser, replacing the current address. */
export function loadHomeAfresh(): void {
  window.location.replace('/');
}

type GuestScrimState = {
  /** Whether the screen is dimmed for a guest. */
  dimmed: boolean;
  /** Dims it. */
  dimScreen: () => void;
  /** "Log in" in the top bar, so a sheet can tell a press on it from any other outside the sheet. */
  logIn: RefObject<HTMLElement | null>;
};

/** The screen dimmed for a guest. `AppShell` provides it; outside the shell `dimmed` is false,
 * `dimScreen` does nothing and `logIn` is empty. */
export const GuestScrimContext: Context<GuestScrimState> = createContext<GuestScrimState>({
  dimmed: false,
  dimScreen: () => {},
  logIn: { current: null },
});

/** For a control that does what only a user can, whether or not it writes. The function it returns
 * runs `act` while `useViewer()` answers `user`; otherwise it dims the screen for a guest and runs
 * nothing. */
export function useUserGuard(): (act: () => void) => void {
  const viewer = useViewer();
  const { dimScreen } = useContext(GuestScrimContext);
  return useCallback(
    (act: () => void) => {
      if (viewer === 'user') act();
      else dimScreen();
    },
    [viewer, dimScreen],
  );
}
