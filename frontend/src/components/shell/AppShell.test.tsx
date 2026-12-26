// @vitest-environment jsdom
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { useContext, useEffect, useSyncExternalStore } from 'react';
import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import {
  createMemoryRouter,
  createRoutesFromElements,
  Route,
  RouterProvider,
} from 'react-router-dom';
import { http, HttpResponse } from 'msw';
import { QueryClient, QueryClientProvider, onlineManager } from '@tanstack/react-query';
import { server } from 'src/test/server';
import {
  mockLoading,
  mockSignedOut,
  mockSignedIn,
  openSignIn,
  useUserMock,
} from 'src/test/mocks/clerk';
import AppShell from 'src/components/shell/AppShell';
import { GuestScrimContext, loadHomeAfresh, useUserGuard } from 'src/lib/viewer';

vi.mock('src/lib/viewer', async (importOriginal) => ({
  ...(await importOriginal<typeof import('src/lib/viewer')>()),
  loadHomeAfresh: vi.fn(),
}));

beforeEach(() => {
  vi.clearAllMocks();
  mockSignedOut();
});

function renderShell(initialEntries: string[] = ['/']) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const router = createMemoryRouter(
    createRoutesFromElements(
      <Route element={<AppShell />}>
        <Route path="/" element={<div>home content</div>} />
      </Route>,
    ),
    { initialEntries },
  );
  return render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

describe('AppShell', () => {
  it('renders the top bar and the routed page content, and no search', () => {
    renderShell();

    expect(screen.getByRole('button', { name: 'Open menu' })).toBeInTheDocument();
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(screen.getByText('home content')).toBeInTheDocument();
  });

  it('opens the side drawer when the hamburger is clicked', async () => {
    const user = userEvent.setup();
    renderShell();

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Open menu' }));

    // Radix hides the rest of the page (including the now "Close menu"
    // hamburger) from the accessibility tree while the modal drawer is
    // trapped, so the queryable close paths here are Esc/scrim/item-click.
    expect(screen.getByRole('dialog', { name: 'Main menu' })).toBeInTheDocument();
  });

  it('closes the drawer when the hamburger is clicked again while open', async () => {
    const user = userEvent.setup();
    renderShell();

    const hamburger = screen.getByRole('button', { name: 'Open menu' });
    await user.click(hamburger);
    expect(screen.getByRole('dialog')).toBeInTheDocument();

    // The hamburger is still visually the top bar's close control, and
    // remains genuinely clickable (pointer-events-auto overrides the
    // pointer-events:none Radix puts on <body> for everything else while
    // the modal drawer is trapped) — clicking it again should close it.
    await user.click(hamburger);

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('returns focus to the hamburger when the drawer closes via Escape', async () => {
    const user = userEvent.setup();
    renderShell();

    const hamburger = screen.getByRole('button', { name: 'Open menu' });
    await user.click(hamburger);
    expect(screen.getByRole('dialog')).toBeInTheDocument();

    await user.keyboard('{Escape}');

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(hamburger).toHaveFocus();
  });

  it('opens the account sheet when the avatar is clicked, not the drawer, without navigating', async () => {
    mockSignedIn({ username: 'ada' });
    const user = userEvent.setup();
    renderShell();

    await user.click(screen.getByRole('button', { name: /account menu/i }));

    expect(screen.getByRole('dialog', { name: 'ada' })).toBeInTheDocument();
    expect(screen.getByText('home content')).toBeInTheDocument();
  });

  it('never has the drawer and the account sheet open at the same time', async () => {
    mockSignedIn({ username: 'ada' });
    const user = userEvent.setup();
    renderShell();

    await user.click(screen.getByRole('button', { name: 'Open menu' }));
    expect(screen.getAllByRole('dialog')).toHaveLength(1);

    // The drawer is modal: Radix hides everything outside its trapped
    // content from the accessibility tree (and blocks its pointer events),
    // so the avatar isn't even queryable while it's open — proving the two
    // overlays can't both be open through the UI.
    expect(screen.queryByRole('button', { name: /account menu/i })).not.toBeInTheDocument();
    expect(screen.getByRole('dialog', { name: 'Main menu' })).toBeInTheDocument();
  });
});

describe('AppShell viewer', () => {
  it('draws the header and no page while the viewer is loading', () => {
    mockLoading();
    renderShell();

    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open menu' })).toBeInTheDocument();
    expect(screen.getByRole('main')).toBeEmptyDOMElement();
  });

  it('stops drawing the page and loads Home afresh once when the viewer changes between guest and user', () => {
    // Clerk's answer, held where a change re-renders the shell as Clerk's own hook would.
    let signedIn = false;
    const listeners = new Set<() => void>();
    const subscribe = (listener: () => void) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    };
    useUserMock.mockImplementation(() => {
      const isSignedIn = useSyncExternalStore(subscribe, () => signedIn);
      return { isLoaded: true, isSignedIn, user: isSignedIn ? { id: 'user_1' } : null };
    });
    const signIn = (next: boolean) =>
      act(() => {
        signedIn = next;
        listeners.forEach((listener) => listener());
      });

    for (const startsSignedIn of [false, true]) {
      vi.mocked(loadHomeAfresh).mockClear();
      signedIn = startsSignedIn;
      const { unmount } = renderShell();
      expect(screen.getByText('home content')).toBeInTheDocument();

      signIn(!startsSignedIn);
      expect(screen.queryByText('home content')).not.toBeInTheDocument();
      expect(screen.getByRole('button', { name: 'Open menu' })).toBeInTheDocument();
      expect(loadHomeAfresh).toHaveBeenCalledTimes(1);

      signIn(startsSignedIn);
      signIn(!startsSignedIn);
      expect(loadHomeAfresh).toHaveBeenCalledTimes(1);
      unmount();
    }
  });
});

describe('AppShell header height', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    document.documentElement.style.removeProperty('--app-header-height');
  });

  it('writes the header height to --app-header-height, follows it, and stops on unmount', () => {
    let headerHeight = 114;
    // Calls back for the header until it is no longer observed, as a browser's observer does.
    let headerResized: () => void = () => {};
    vi.stubGlobal(
      'ResizeObserver',
      class {
        callback: () => void;
        constructor(callback: () => void) {
          this.callback = callback;
        }
        observe(target: Element) {
          if (target.tagName === 'HEADER') headerResized = this.callback;
        }
        unobserve(target: Element) {
          if (target.tagName === 'HEADER') headerResized = () => {};
        }
        disconnect() {
          headerResized = () => {};
        }
      },
    );
    const realRect = HTMLElement.prototype.getBoundingClientRect;
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (
      this: HTMLElement,
    ) {
      return this.tagName === 'HEADER'
        ? new DOMRect(0, 0, 390, headerHeight)
        : realRect.call(this);
    });
    const readVariable = () =>
      document.documentElement.style.getPropertyValue('--app-header-height');

    const { unmount } = renderShell();
    expect(readVariable()).toBe('114px');

    headerHeight = 172;
    act(() => headerResized());
    expect(readVariable()).toBe('172px');

    unmount();
    headerHeight = 230;
    act(() => headerResized());
    expect(readVariable()).toBe('172px');
  });
});

describe('AppShell connection banner', () => {
  // A user, so the guest's banner never stands among the statuses these cases read.
  beforeEach(() => {
    mockSignedIn();
  });

  afterEach(() => {
    onlineManager.setOnline(true);
  });

  it('shows no banner while the health probe answers ok', async () => {
    let probed = false;
    server.use(
      http.get('*/api/health', () => {
        probed = true;
        return HttpResponse.json({ status: 'ok' });
      }),
    );
    renderShell();

    await waitFor(() => expect(probed).toBe(true));
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
  });

  it('shows the server-trouble banner when the probe answers 503', async () => {
    server.use(
      http.get('*/api/health', () =>
        HttpResponse.json(
          {
            detail: {
              code: 'database_unavailable',
              message: 'Flashy is temporarily unavailable.',
            },
          },
          { status: 503 },
        ),
      ),
    );
    renderShell();

    expect(await screen.findByRole('status')).toHaveTextContent(
      'Flashy is having trouble right now. Retrying automatically.',
    );
  });

  it("shows the can't-connect banner when the probe gets no response", async () => {
    server.use(http.get('*/api/health', () => HttpResponse.error()));
    renderShell();

    expect(await screen.findByRole('status')).toHaveTextContent(
      "Can't reach Flashy. Check your connection; retrying automatically.",
    );
  });

  it('shows the offline banner when the browser goes offline', async () => {
    renderShell();
    act(() => onlineManager.setOnline(false));

    expect(await screen.findByRole('status')).toHaveTextContent(
      "You're offline. Flashy will reconnect automatically.",
    );
  });
});

describe('AppShell example banner', () => {
  it('shows the example banner to a guest, beneath the connection banner, and to no user', async () => {
    const example = 'This is an example. Log in to use all of Flashy.';
    server.use(
      http.get('*/api/health', () =>
        HttpResponse.json(
          { detail: { code: 'database_unavailable', message: 'x' } },
          { status: 503 },
        ),
      ),
    );
    const { unmount } = renderShell();

    await waitFor(() => expect(screen.getAllByRole('status')).toHaveLength(2));
    const [connection, guest] = screen.getAllByRole('status');
    expect(connection).toHaveTextContent(
      'Flashy is having trouble right now. Retrying automatically.',
    );
    expect(guest).toHaveTextContent(example);
    const topBarButton = screen.getByRole('button', { name: 'Open menu' });
    expect(
      guest!.compareDocumentPosition(topBarButton) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    unmount();

    mockSignedIn();
    renderShell();
    await screen.findByRole('status');
    expect(screen.queryByText(example)).not.toBeInTheDocument();
  });
});

describe("AppShell guest's dimmed screen", () => {
  /** A page whose one control does what only a user can, beneath the shell, and which says what
   * the context tells it of the screen. */
  function GuardedPage() {
    const guard = useUserGuard();
    const { dimmed } = useContext(GuestScrimContext);
    return (
      <>
        <button type="button" onClick={() => guard(() => {})}>
          Start run
        </button>
        <span>{dimmed ? 'told dimmed' : 'told not dimmed'}</span>
      </>
    );
  }

  it("dims the screen from the context and brings it back on a press on Log in, on a press on the guest's banner and on a change of address", async () => {
    const user = userEvent.setup();
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const router = createMemoryRouter(
      createRoutesFromElements(
        <Route element={<AppShell />}>
          <Route path="/" element={<GuardedPage />} />
          <Route path="/practices" element={<div>practices content</div>} />
        </Route>,
      ),
      { initialEntries: ['/'] },
    );
    render(
      <QueryClientProvider client={queryClient}>
        <RouterProvider router={router} />
      </QueryClientProvider>,
    );
    const scrim = () => screen.queryByTestId('scrim');
    const startRun = () => screen.getByRole('button', { name: 'Start run' });
    expect(scrim()).not.toBeInTheDocument();
    expect(screen.getByText('told not dimmed')).toBeInTheDocument();

    await user.click(startRun());
    expect(scrim()).toBeInTheDocument();
    expect(screen.getByText('told dimmed')).toBeInTheDocument();
    expect(startRun()).toHaveFocus();
    // No sentence comes with the press: the guest's banner is the shell's one status.
    const statuses = screen.getAllByRole('status');
    expect(statuses).toHaveLength(1);
    expect(statuses[0]).toHaveTextContent(/^This is an example\. Log in to use all of Flashy\.$/);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Log in' }));
    expect(scrim()).not.toBeInTheDocument();
    expect(openSignIn).toHaveBeenCalledTimes(1);
    expect(screen.getByText('told not dimmed')).toBeInTheDocument();

    await user.click(startRun());
    expect(scrim()).toBeInTheDocument();
    await user.click(screen.getByRole('status'));
    expect(scrim()).not.toBeInTheDocument();
    expect(openSignIn).toHaveBeenCalledTimes(1);

    await user.click(startRun());
    expect(scrim()).toBeInTheDocument();
    await act(() => router.navigate('/practices'));
    expect(screen.getByText('practices content')).toBeInTheDocument();
    expect(scrim()).not.toBeInTheDocument();

    // Coming back to the address it was dimmed at does not dim it again.
    await act(() => router.navigate(-1));
    expect(startRun()).toBeInTheDocument();
    expect(scrim()).not.toBeInTheDocument();
  });

  it('brings the dimmed screen back on Enter and on Space, which press nothing beneath it but Log in', async () => {
    const user = userEvent.setup();
    const router = createMemoryRouter(
      createRoutesFromElements(
        <Route element={<AppShell />}>
          <Route path="/" element={<GuardedPage />} />
        </Route>,
      ),
    );
    render(
      <QueryClientProvider
        client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}
      >
        <RouterProvider router={router} />
      </QueryClientProvider>,
    );
    const scrim = () => screen.queryByTestId('scrim');
    const startRun = screen.getByRole('button', { name: 'Start run' });
    const logIn = screen.getByRole('button', { name: 'Log in' });

    for (const key of ['{Enter}', ' ']) {
      startRun.focus();
      await user.keyboard('{Enter}');
      expect(scrim()).toBeInTheDocument();
      // A press of "Start run" again would dim the screen once more.
      await user.keyboard(key);
      expect(scrim()).not.toBeInTheDocument();
      expect(screen.getByText('told not dimmed')).toBeInTheDocument();
      expect(startRun).toHaveFocus();
    }
    expect(openSignIn).not.toHaveBeenCalled();

    for (const [i, key] of ['{Enter}', ' '].entries()) {
      startRun.focus();
      await user.keyboard('{Enter}');
      expect(scrim()).toBeInTheDocument();
      logIn.focus();
      await user.keyboard(key);
      expect(scrim()).not.toBeInTheDocument();
      expect(openSignIn).toHaveBeenCalledTimes(i + 1);
    }
  });

  it("dims the screen over the shell's own sheet, which one Escape or one press leaves open and a press on Log in closes", async () => {
    const user = userEvent.setup();
    server.use(http.get('*/api/decks', () => HttpResponse.json([])));
    let dimScreen = () => {};
    function Page() {
      const guard = useUserGuard();
      useEffect(() => {
        dimScreen = () => guard(() => {});
      }, [guard]);
      return null;
    }
    const router = createMemoryRouter(
      createRoutesFromElements(
        <Route element={<AppShell />}>
          <Route path="/" element={<Page />} />
        </Route>,
      ),
    );
    render(
      <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
        <RouterProvider router={router} />
      </QueryClientProvider>,
    );
    const sheet = () => screen.queryByRole('dialog', { name: 'New' });
    const logIn = screen.getByRole('button', { name: 'Log in' });
    await user.click(screen.getByRole('button', { name: 'New' }));
    // The sheet's own overlay is a scrim too; the dimmed screen's is any other.
    const sheetScrim = screen.getByTestId('scrim');
    const guestScrim = () => screen.queryAllByTestId('scrim').find((scrim) => scrim !== sheetScrim);

    act(() => dimScreen());
    expect(guestScrim()).toBeDefined();
    // Above the sheet's own overlay, z-20, and its panel, z-30.
    expect(guestScrim()).toHaveClass('z-50');
    await user.keyboard('{Escape}');
    expect(guestScrim()).toBeUndefined();
    expect(sheet()).toBeInTheDocument();

    act(() => dimScreen());
    await user.click(guestScrim()!);
    expect(guestScrim()).toBeUndefined();
    expect(sheet()).toBeInTheDocument();

    act(() => dimScreen());
    await user.click(logIn);
    expect(guestScrim()).toBeUndefined();
    expect(sheet()).not.toBeInTheDocument();
    expect(openSignIn).toHaveBeenCalledTimes(1);
  });
});
