// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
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
    expect(screen.getAllByRole('listitem').map((item) => item.textContent)).toEqual([
      'ChatGPTConnected 2026-12-01Disconnect',
      'Claude CodeConnected 2026-11-30Disconnect',
    ]);
  });

  it('says "Loading assistants…" while the list loads, and with no assistant shows the line and nothing beneath', async () => {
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
});
