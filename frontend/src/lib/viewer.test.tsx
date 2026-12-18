// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { renderHook } from '@testing-library/react';
import { mockLoading, mockSignedIn, mockSignedOut } from 'src/test/mocks/clerk';
import { GuestScrimContext, loadHomeAfresh, useUserGuard, useViewer } from 'src/lib/viewer';

afterEach(() => {
  vi.unstubAllEnvs();
});

describe('useViewer', () => {
  it('answers loading until Clerk has loaded, then guest with no session and user with one', () => {
    vi.stubEnv('VITE_DEV_AUTH', '');
    mockLoading();
    const { result, rerender } = renderHook(() => useViewer());
    expect(result.current).toBe('loading');

    mockSignedOut();
    rerender();
    expect(result.current).toBe('guest');

    mockSignedIn();
    rerender();
    expect(result.current).toBe('user');
  });

  it('answers user for a guest in development with VITE_DEV_AUTH set, and guest without it', () => {
    vi.stubEnv('DEV', true);
    vi.stubEnv('VITE_DEV_AUTH', '1');
    mockSignedOut();
    const { result, rerender } = renderHook(() => useViewer());
    expect(result.current).toBe('user');

    vi.stubEnv('VITE_DEV_AUTH', '');
    rerender();
    expect(result.current).toBe('guest');

    // A production build leaves a guest a guest whatever the switch holds.
    vi.stubEnv('DEV', false);
    vi.stubEnv('VITE_DEV_AUTH', '1');
    rerender();
    expect(result.current).toBe('guest');

    // The switch never turns a Clerk still loading into a user.
    vi.stubEnv('DEV', true);
    mockLoading();
    rerender();
    expect(result.current).toBe('loading');
  });
});

describe('useUserGuard', () => {
  it('runs the act for a user, and for a guest dims the screen and runs nothing', () => {
    vi.stubEnv('VITE_DEV_AUTH', '');
    const dimScreen = vi.fn();
    const act = vi.fn();
    const scrim = { dimmed: false, dimScreen, logIn: { current: null } };
    const wrapper = ({ children }: { children: ReactNode }) => (
      <GuestScrimContext.Provider value={scrim}>{children}</GuestScrimContext.Provider>
    );
    mockSignedIn();
    const { result, rerender } = renderHook(() => useUserGuard(), { wrapper });

    result.current(act);
    expect(act).toHaveBeenCalledTimes(1);
    expect(dimScreen).not.toHaveBeenCalled();

    mockSignedOut();
    rerender();
    result.current(act);
    expect(act).toHaveBeenCalledTimes(1);
    expect(dimScreen).toHaveBeenCalledTimes(1);
  });
});

describe('loadHomeAfresh', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('loads Home in the place of the current address', () => {
    const replace = vi.fn();
    const assign = vi.fn();
    vi.stubGlobal('location', { replace, assign });

    loadHomeAfresh();

    expect(replace).toHaveBeenCalledExactlyOnceWith('/');
    expect(assign).not.toHaveBeenCalled();
  });
});
