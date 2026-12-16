// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import type { components } from 'src/api/types';
import { server } from 'src/test/server';
import { renderWithProviders } from 'src/test/testUtils';
import SettingsPage from 'src/pages/SettingsPage';

type Assistant = components['schemas']['AssistantRead'];

const BASE = 'http://localhost:8000';
const INVITATION = 'Let an AI assistant build decks with you.';
const SERVER_TROUBLE = 'Flashy is having trouble right now. Try again in a moment.';

const chatgpt: Assistant = {
  id: 'assistant_2',
  name: 'ChatGPT',
  unnamed_number: null,
  step: 'make',
  connected_day: '2026-12-01',
};
const claude: Assistant = {
  id: 'assistant_1',
  name: 'Claude Code',
  unnamed_number: null,
  step: 'make',
  connected_day: '2026-11-30',
};

/** A promise and the function that fulfils it, to hold an answer back until a test has looked. */
function gate() {
  let open = () => {};
  const opened = new Promise<void>((resolve) => {
    open = resolve;
  });
  return { open, opened };
}

/** Serves `connected` as the user's assistants, and answers each DELETE with `status` once `held`
 * is fulfilled, taking the assistant away when that is 204. */
function serveAssistants(
  connected: Assistant[],
  { status = 204, held = Promise.resolve() }: { status?: number; held?: Promise<void> } = {},
) {
  const served = { assistants: connected, reads: 0, deleted: [] as string[] };
  server.use(
    http.get(`${BASE}/api/assistants`, () => {
      served.reads += 1;
      return HttpResponse.json({
        assistants_url: 'https://flashy.test/mcp',
        assistants: served.assistants,
      });
    }),
    http.delete(`${BASE}/api/assistants/:id`, async ({ params }) => {
      served.deleted.push(String(params.id));
      await held;
      if (status !== 204) return HttpResponse.json({ detail: 'developer text' }, { status });
      served.assistants = served.assistants.filter((assistant) => assistant.id !== params.id);
      return new HttpResponse(null, { status });
    }),
  );
  return served;
}

async function blockOf(name: string): Promise<HTMLElement> {
  return (await screen.findByText(name)).closest('li')!;
}

/** Serves `connected` as the user's assistants, and answers each PATCH in turn as `answers` says,
 * once its `held` is fulfilled, or at once with 204 past their end. `readable` is whether the list
 * loads. */
function serveMoves(connected: Assistant[], answers: { status?: number; held?: Promise<void> }[]) {
  const served = {
    assistants: connected,
    reads: 0,
    readable: true,
    moves: [] as [string, Assistant['step']][],
  };
  server.use(
    http.get(`${BASE}/api/assistants`, () => {
      served.reads += 1;
      if (!served.readable) return HttpResponse.json({}, { status: 500 });
      return HttpResponse.json({
        assistants_url: 'https://flashy.test/mcp',
        assistants: served.assistants,
      });
    }),
    http.patch(`${BASE}/api/assistants/:id`, async ({ params, request }) => {
      const { step } = (await request.json()) as { step: Assistant['step'] };
      const { status = 204, held } = answers[served.moves.length] ?? {};
      served.moves.push([String(params.id), step]);
      await held;
      if (status !== 204) return HttpResponse.json({ detail: 'developer text' }, { status });
      served.assistants = served.assistants.map((assistant) =>
        assistant.id === params.id ? { ...assistant, step } : assistant,
      );
      return new HttpResponse(null, { status });
    }),
  );
  return served;
}

const knobOf = (name: string) => screen.findByRole('slider', { name });

/** Watches `knob` from now on; the function it returns gives every place it has been drawn on
 * since, in order, so a place it jumps back to for a moment is seen. */
function placesOf(knob: HTMLElement): () => (string | null)[] {
  const places: (string | null)[] = [];
  const observer = new MutationObserver((records) => {
    records.forEach(() => places.push(knob.getAttribute('aria-valuetext')));
  });
  observer.observe(knob, { attributeFilter: ['aria-valuetext'] });
  return () => places;
}

/** Waits past the last answer, for what it draws. */
const settled = () => act(() => new Promise((resolve) => setTimeout(resolve, 50)));

const connectButton = () => screen.getByRole('button', { name: 'Connect an assistant' });
const connectSheet = () => screen.queryByRole('dialog', { name: 'Connect an assistant' });

/** The page's words in order, its headings included. */
const words = (container: HTMLElement) =>
  [...container.querySelectorAll('h1, h2, p, li')].map((element) => element.textContent);

describe('SettingsPage', () => {
  it('heads the page and the tab "Settings", and lists the assistants in the order the API gives', async () => {
    serveAssistants([chatgpt, claude]);
    renderWithProviders(<SettingsPage />, ['/settings']);

    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('Settings');
    expect(document.title).toBe('Settings · Flashy');
    expect(screen.getByRole('heading', { level: 2 })).toHaveTextContent('AI assistants');
    await screen.findByText('ChatGPT');
    const [first, second, ...rest] = screen.getAllByRole('listitem');
    expect(first).toHaveTextContent(/^ChatGPTConnected 2026-12-01Disconnect/);
    expect(second).toHaveTextContent(/^Claude CodeConnected 2026-11-30Disconnect/);
    expect(rest).toEqual([]);
  });

  it('says "Loading assistants…" while the list loads, and with no assistant nothing between the line and the button', async () => {
    const { open, opened } = gate();
    server.use(
      http.get(`${BASE}/api/assistants`, async () => {
        await opened;
        return HttpResponse.json({ assistants_url: 'https://flashy.test/mcp', assistants: [] });
      }),
    );
    const { container } = renderWithProviders(<SettingsPage />, ['/settings']);
    expect(words(container)).toEqual([
      'Settings',
      'AI assistants',
      INVITATION,
      'Loading assistants…',
    ]);

    open();

    await waitFor(() =>
      expect(words(container)).toEqual(['Settings', 'AI assistants', INVITATION]),
    );
    expect(screen.queryByRole('list')).not.toBeInTheDocument();
    expect(screen.getByText(INVITATION).nextElementSibling).toBe(connectButton());
  });

  it('says so when the list will not load', async () => {
    server.use(http.get(`${BASE}/api/assistants`, () => HttpResponse.json({}, { status: 500 })));
    renderWithProviders(<SettingsPage />, ['/settings']);

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not load assistants.');
    expect(screen.queryByText('Loading assistants…')).not.toBeInTheDocument();
  });

  it('sends one DELETE at one press and none at a press while it is answered, and the assistant is gone after', async () => {
    const user = userEvent.setup();
    const { open, opened } = gate();
    const served = serveAssistants([chatgpt, claude], { held: opened });
    renderWithProviders(<SettingsPage />, ['/settings']);
    const disconnect = within(await blockOf('Claude Code')).getByRole('button', {
      name: 'Disconnect',
    });

    await user.click(disconnect);
    await waitFor(() => expect(served.deleted).toEqual(['assistant_1']));
    await user.click(disconnect);
    open();

    await waitFor(() => expect(screen.queryByText('Claude Code')).not.toBeInTheDocument());
    expect(screen.getByText('ChatGPT')).toBeInTheDocument();
    expect(served.deleted).toEqual(['assistant_1']);
  });

  it('leaves the assistant at a failure, says why in its block alone, and reads the list again', async () => {
    const user = userEvent.setup();
    const served = serveAssistants([chatgpt, claude], { status: 500 });
    renderWithProviders(<SettingsPage />, ['/settings']);
    const block = await blockOf('Claude Code');

    await user.click(within(block).getByRole('button', { name: 'Disconnect' }));

    expect(await within(block).findByRole('alert')).toHaveTextContent(SERVER_TROUBLE);
    expect(screen.getAllByRole('alert')).toHaveLength(1);
    await waitFor(() => expect(served.reads).toBe(2));
    expect(screen.getByText('Claude Code')).toBeInTheDocument();
  });

  it('sends one PATCH for a move, and the knob stays on the step from the press until after the list is read again', async () => {
    const user = userEvent.setup();
    const { open, opened } = gate();
    const served = serveMoves([chatgpt, claude], [{ held: opened }]);
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');
    const places = placesOf(knob);

    knob.focus();
    await user.keyboard('{ArrowRight}');
    await waitFor(() => expect(served.moves).toEqual([['assistant_1', 'change']]));
    expect(knob).toHaveAttribute('aria-valuetext', 'Change');
    expect(served.reads).toBe(1);

    open();

    await waitFor(() => expect(served.reads).toBe(2));
    await settled();
    expect(places()).toEqual(['Change']);
    expect(served.moves).toHaveLength(1);
    expect(await knobOf('ChatGPT')).toHaveAttribute('aria-valuetext', 'Make');
  });

  it('never draws the knob back on the step a drag left', async () => {
    const { open, opened } = gate();
    const served = serveMoves([claude], [{ held: opened }]);
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');
    const places = placesOf(knob);
    // jsdom lays nothing out, so the track is given a width of 300.
    const track = knob.closest<HTMLElement>('[data-orientation]:not([role])')!;
    track.getBoundingClientRect = () => new DOMRect(0, 0, 300, 28);

    fireEvent.pointerDown(knob, { pointerId: 1, clientX: 100 });
    fireEvent.pointerMove(knob, { pointerId: 1, clientX: 300 });
    fireEvent.pointerUp(knob, { pointerId: 1, clientX: 300 });
    fireEvent.lostPointerCapture(knob, { pointerId: 1 });
    await waitFor(() => expect(served.moves).toEqual([['assistant_1', 'delete']]));
    open();

    await waitFor(() => expect(served.reads).toBe(2));
    await settled();
    expect(places()).toEqual(['Delete']);
  });

  it('leaves the row and the knob on the second of two moves made one after the other', async () => {
    const user = userEvent.setup();
    const { open, opened } = gate();
    const served = serveMoves([claude], [{ held: opened }]);
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');
    const places = placesOf(knob);

    knob.focus();
    await user.keyboard('{ArrowRight}{ArrowRight}');
    await waitFor(() => expect(served.moves).toEqual([['assistant_1', 'change']]));
    open();

    await waitFor(() =>
      expect(served.moves).toEqual([
        ['assistant_1', 'change'],
        ['assistant_1', 'delete'],
      ]),
    );
    await waitFor(() => expect(served.reads).toBe(3));
    await settled();
    expect(served.assistants[0]!.step).toBe('delete');
    expect(places()).toEqual(['Change', 'Delete']);
  });

  it('puts the knob back when a move fails, says why in its block alone, and forgets it at the next move', async () => {
    const user = userEvent.setup();
    const served = serveMoves([chatgpt, claude], [{ status: 500 }]);
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');

    knob.focus();
    await user.keyboard('{ArrowRight}');

    expect(await within(await blockOf('Claude Code')).findByRole('alert')).toHaveTextContent(
      SERVER_TROUBLE,
    );
    expect(screen.getAllByRole('alert')).toHaveLength(1);
    expect(knob).toHaveAttribute('aria-valuetext', 'Make');
    await waitFor(() => expect(served.reads).toBe(2));

    await user.keyboard('{ArrowLeft}');

    await waitFor(() => expect(served.reads).toBe(3));
    await settled();
    expect(knob).toHaveAttribute('aria-valuetext', 'Read');
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('forgets a failed disconnecting at the next move', async () => {
    const user = userEvent.setup();
    serveMoves([claude], []);
    server.use(
      http.delete(`${BASE}/api/assistants/:id`, () => HttpResponse.json({}, { status: 500 })),
    );
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');
    await user.click(screen.getByRole('button', { name: 'Disconnect' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(SERVER_TROUBLE);

    knob.focus();
    await user.keyboard('{ArrowRight}');

    await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
  });

  it('keeps the step the server took when the list will not be read again', async () => {
    const user = userEvent.setup();
    const served = serveMoves([claude], []);
    renderWithProviders(<SettingsPage />, ['/settings']);
    const knob = await knobOf('Claude Code');
    const places = placesOf(knob);
    served.readable = false;

    knob.focus();
    await user.keyboard('{ArrowRight}');

    expect(await screen.findByText('Could not load assistants.')).toBeInTheDocument();
    await settled();
    expect(places()).toEqual(['Change']);
  });
});

describe('SettingsPage, connecting an assistant', () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  /** Lets `ms` pass, and the answers to what was sent meanwhile arrive. */
  const pass = (ms: number) => act(() => vi.advanceTimersByTimeAsync(ms));

  /** Serves the list as `served` holds it from one read to the next, and draws the page with a
   * clock the test moves. */
  async function renderConnecting(assistants: Assistant[], readable = true) {
    vi.useFakeTimers();
    const served = { assistants, readable, reads: 0 };
    server.use(
      http.get(`${BASE}/api/assistants`, () => {
        served.reads += 1;
        if (!served.readable) return HttpResponse.json({}, { status: 500 });
        return HttpResponse.json({
          assistants_url: 'https://flashy.test/mcp',
          assistants: served.assistants,
        });
      }),
    );
    renderWithProviders(<SettingsPage />, ['/settings']);
    await pass(100);
    expect(served.reads).toBe(1);
    return served;
  }

  it('has the button beneath the list with no assistant, with one, while the list loads and when it will not load', async () => {
    const { open, opened } = gate();
    let status = 200;
    server.use(
      http.get(`${BASE}/api/assistants`, async () => {
        await opened;
        return HttpResponse.json({ assistants_url: 'x', assistants: [claude] }, { status });
      }),
    );
    const { unmount } = renderWithProviders(<SettingsPage />, ['/settings']);
    expect(screen.getByText('Loading assistants…').nextElementSibling).toBe(connectButton());
    open();
    await screen.findByText('Claude Code');
    expect(screen.getByRole('list').nextElementSibling).toBe(connectButton());
    unmount();

    status = 500;
    renderWithProviders(<SettingsPage />, ['/settings']);
    expect((await screen.findByRole('alert')).nextElementSibling).toBe(connectButton());
  });

  it("opens the sheet with the API's address", async () => {
    await renderConnecting([]);
    expect(connectSheet()).not.toBeInTheDocument();

    fireEvent.click(connectButton());

    expect(within(connectSheet()!).getByRole('textbox')).toHaveValue('https://flashy.test/mcp');
  });

  it('closes the sheet once a list read again holds a new assistant, and shows the assistant', async () => {
    const served = await renderConnecting([claude]);
    fireEvent.click(connectButton());

    await pass(4900);
    expect(served.reads).toBe(1);
    await pass(200);
    expect(served.reads).toBe(2);
    expect(connectSheet()).toBeInTheDocument();

    served.assistants = [chatgpt, claude];
    await pass(5000);

    expect(connectSheet()).not.toBeInTheDocument();
    expect(screen.getAllByRole('listitem')[0]).toHaveTextContent('ChatGPT');
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(connectButton()).toHaveFocus();
  });

  it('leaves the sheet open when a list read again has lost an assistant or will not load', async () => {
    const served = await renderConnecting([chatgpt, claude]);
    fireEvent.click(connectButton());

    served.assistants = [claude];
    await pass(5100);
    expect(served.reads).toBe(2);
    expect(connectSheet()).toBeInTheDocument();

    served.readable = false;
    await pass(5000);
    expect(served.reads).toBe(3);
    expect(connectSheet()).toBeInTheDocument();
    expect(within(connectSheet()!).queryByRole('alert')).not.toBeInTheDocument();
  });

  it('compares with the first list to load after the sheet opened when none had loaded by then', async () => {
    const served = await renderConnecting([claude], false);
    fireEvent.click(connectButton());

    served.readable = true;
    await pass(5100);
    expect(served.reads).toBe(2);
    expect(connectSheet()).toBeInTheDocument();

    served.assistants = [chatgpt, claude];
    await pass(5000);
    expect(connectSheet()).not.toBeInTheDocument();
  });

  it('compares with the list as it stands each time the sheet opens', async () => {
    const served = await renderConnecting([]);
    fireEvent.click(connectButton());
    served.assistants = [claude];
    await pass(5100);
    expect(connectSheet()).not.toBeInTheDocument();

    fireEvent.click(connectButton());
    await pass(5100);

    expect(connectSheet()).toBeInTheDocument();
  });

  it('reads the list no more on the interval once the sheet is closed', async () => {
    const served = await renderConnecting([claude]);
    fireEvent.click(connectButton());
    await pass(5100);
    expect(served.reads).toBe(2);

    fireEvent.keyDown(connectSheet()!, { key: 'Escape' });
    expect(connectSheet()).not.toBeInTheDocument();
    await pass(20_000);

    expect(served.reads).toBe(2);
  });
});
