// @vitest-environment jsdom
import { describe, it, expect, onTestFinished, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { Route, Routes, useLocation } from 'react-router-dom';
import { server } from 'src/test/server';
import { renderWithProviders } from 'src/test/testUtils';
import HomePage from 'src/pages/HomePage';
import { mockSignedOut } from 'src/test/mocks/clerk';
import { GuestScrimContext } from 'src/lib/viewer';
import type { components } from 'src/api/types';

type HomeRead = components['schemas']['HomeRead'];
type HomeRun = components['schemas']['HomeRun'];
type ChangeKind = components['schemas']['ChangeKind'];

const BASE = 'http://localhost:8000';
const MAIN_ACTION_CLASS = 'bg-(--color-main-action)';

const homeRun = (id: string, practiceName: string, status: HomeRun['status']): HomeRun => ({
  id,
  practice_id: `practice-of-${id}`,
  practice_name: practiceName,
  status,
  day: '2026-11-01',
  day_index: 0,
  created_at: '2026-11-01T00:00:00Z',
  last_activity_at: '2026-11-01T00:00:00Z',
  reached_cards: 1,
  counted_cards: 4,
  decks: [{ deck_id: `deck-of-${id}`, deck_name: `Deck of ${practiceName}` }],
  progress:
    status === 'active'
      ? { total_cards: 4, passed: 1, still_failed: 0, retry_pending: 0, unseen: 3 }
      : null,
});
const activeRun = (id: string, practiceName: string) => homeRun(id, practiceName, 'active');
const completedRun = (id: string, practiceName: string) => homeRun(id, practiceName, 'completed');

function LocationProbe() {
  const location = useLocation();
  return <span data-testid="location">{`${location.pathname}${location.search}`}</span>;
}

function SearchProbe() {
  const location = useLocation();
  return <span data-testid="search">{location.search}</span>;
}

/** The method and path of every request other than a GET sent from here to the test's end. */
function recordWrites(): string[] {
  const writes: string[] = [];
  const record = ({ request }: { request: Request }) => {
    if (request.method !== 'GET') writes.push(`${request.method} ${new URL(request.url).pathname}`);
  };
  server.events.on('request:start', record);
  onTestFinished(() => {
    server.events.removeListener('request:start', record);
  });
  return writes;
}

/** Renders Home; `dimScreen` stands for the shell's dimming of the screen. */
function renderHome(home: Partial<HomeRead>, address = '/', dimScreen: () => void = () => {}) {
  server.use(
    http.get(`${BASE}/api/home`, () =>
      HttpResponse.json({ steps: null, active_runs: [], recent_runs: [], ...home }),
    ),
  );
  return renderWithProviders(
    <GuestScrimContext.Provider value={{ dimmed: false, dimScreen, logIn: { current: null } }}>
      <Routes>
        <Route
          path="/"
          element={
            <>
              <HomePage />
              <SearchProbe />
            </>
          }
        />
        <Route path="*" element={<LocationProbe />} />
      </Routes>
    </GuestScrimContext.Provider>,
    [address],
  );
}

const breakdownCard = (id: string, change: ChangeKind) => ({
  card_id: id,
  primary_field: { field_def_id: `front-${id}`, name: 'Front', type: 'text', value: id },
  readiness: 0.5,
  delta: 0,
  change,
  fields: [],
  attempts: [],
});

describe('HomePage', () => {
  it('titles the browser tab and heads the page', async () => {
    renderHome({});
    expect(await screen.findByRole('heading', { level: 1, name: 'Home' })).toBeInTheDocument();
    expect(document.title).toBe('Home · Flashy');
  });

  describe('the steps', () => {
    const steps = (hasDeck: boolean, hasCard: boolean, practiceId: string | null = null) => ({
      has_deck: hasDeck,
      has_card: hasCard,
      practice_id: practiceId,
    });
    const NO_CARDS =
      "This run would have no cards. Either the practice's decks have no cards, or every card is blank in every field one side shows.";

    it('a user with nothing made reads "0 of 4" over New deck, New card, New practice and Start run', async () => {
      renderHome({ steps: steps(false, false) });

      const list = await screen.findByRole('list', { name: 'Your first practice' });
      expect(
        screen.getByRole('heading', { level: 2, name: 'Your first practice' }),
      ).toBeInTheDocument();
      expect(screen.getByText('0 of 4')).toBeInTheDocument();
      expect(
        within(list)
          .getAllByRole('listitem')
          .map((item) => item.textContent),
      ).toEqual(['1New deck', '2New card', '3New practice', '4Start run']);
      expect(within(list).queryByRole('button')).not.toBeInTheDocument();
    });

    it('counts the one done, strikes it and makes the next the one main action', async () => {
      renderHome({ steps: steps(true, false) });

      const list = await screen.findByRole('list', { name: 'Your first practice' });
      expect(screen.getByText('1 of 4')).toBeInTheDocument();
      expect(within(list).getAllByRole('listitem')).toHaveLength(4);

      expect(within(list).getByText('New deck')).toHaveClass('line-through');

      // The next step is the only link, so nothing else on the list can be followed or yellow.
      const link = within(list).getByRole('link');
      expect(link).toHaveTextContent('New card');
      expect(link).toHaveAttribute('href', '/cards/new?cancelTo=%2F');
      expect(link).toHaveClass(MAIN_ACTION_CLASS);

      expect(within(list).getByText('New practice')).not.toHaveClass('line-through');
      expect(within(list).queryByRole('button')).not.toBeInTheDocument();
      expect(screen.getAllByRole('link')).toHaveLength(1);
    });

    it.each([
      { done: 0, label: 'New deck', href: '/decks/new' },
      { done: 1, label: 'New card', href: '/cards/new' },
      { done: 2, label: 'New practice', href: '/practices/new' },
    ])(
      'with $done done links $label to $href, Cancel returning to Home',
      async ({ done, label, href }) => {
        renderHome({ steps: steps(done >= 1, done >= 2) });

        const link = await screen.findByRole('link', { name: label });
        expect(link).toHaveAttribute('href', `${href}?cancelTo=%2F`);
        expect(screen.getByText(`${done} of 4`)).toBeInTheDocument();
      },
    );

    it('with a practice made reads "3 of 4" and makes Start run the one main action', async () => {
      const { container } = renderHome({ steps: steps(true, true, 'p1') });

      const list = await screen.findByRole('list', { name: 'Your first practice' });
      expect(screen.getByText('3 of 4')).toBeInTheDocument();
      for (const label of ['New deck', 'New card', 'New practice']) {
        expect(within(list).getByText(label)).toHaveClass('line-through');
      }

      const button = within(list).getByRole('button', { name: 'Start run' });
      expect(button).toHaveClass(MAIN_ACTION_CLASS);
      expect(button.querySelector('svg')).toBeNull();
      expect(within(list).queryByRole('link')).not.toBeInTheDocument();
      expect(container.querySelectorAll(`.${CSS.escape(MAIN_ACTION_CLASS)}`)).toHaveLength(1);
    });

    it('Start run starts the newest practice and opens its run', async () => {
      let startedPractice: unknown = null;
      server.use(
        http.post(`${BASE}/api/practices/:practiceId/runs`, ({ params }) => {
          startedPractice = params.practiceId;
          return HttpResponse.json({ id: 'first-run' });
        }),
      );
      renderHome({ steps: steps(true, true, 'p1') });

      await userEvent.click(await screen.findByRole('button', { name: 'Start run' }));

      await waitFor(() =>
        expect(screen.getByTestId('location')).toHaveTextContent('/runs/first-run'),
      );
      expect(startedPractice).toBe('p1');
    });

    it("a guest's Start run step dims the screen and sends nothing", async () => {
      mockSignedOut();
      const writes = recordWrites();
      const dimScreen = vi.fn();
      renderHome({ steps: steps(true, true, 'p1') }, '/', dimScreen);

      await userEvent.click(await screen.findByRole('button', { name: 'Start run' }));

      expect(dimScreen).toHaveBeenCalledTimes(1);
      expect(screen.queryByTestId('location')).not.toBeInTheDocument();
      expect(writes).toEqual([]);
    });

    it('a start refused for no cards says so beneath the fourth step and keeps the steps', async () => {
      server.use(
        http.post(`${BASE}/api/practices/:practiceId/runs`, () =>
          HttpResponse.json({ detail: { code: 'no_cards', message: 'x' } }, { status: 400 }),
        ),
      );
      renderHome({ steps: steps(true, true, 'p1') });

      await userEvent.click(await screen.findByRole('button', { name: 'Start run' }));

      const alert = await screen.findByRole('alert');
      expect(alert).toHaveTextContent(NO_CARDS);
      const list = screen.getByRole('list', { name: 'Your first practice' });
      const items = within(list).getAllByRole('listitem');
      expect(items).toHaveLength(4);
      expect(items[3]).toContainElement(alert);
      expect(screen.getByText('3 of 4')).toBeInTheDocument();
      expect(screen.queryByTestId('location')).not.toBeInTheDocument();
    });

    it('holds no bar while the user has no practice, and All practices once they have one', async () => {
      const { unmount } = renderHome({ steps: steps(true, true) });

      await screen.findByRole('list', { name: 'Your first practice' });
      expect(screen.queryByTestId('form-bar')).not.toBeInTheDocument();
      expect(screen.queryByRole('link', { name: 'All practices' })).not.toBeInTheDocument();
      unmount();

      renderHome({ steps: steps(true, true, 'p1') });

      await screen.findByRole('list', { name: 'Your first practice' });
      const bar = screen.getByTestId('form-bar');
      const link = within(bar).getByRole('link', { name: 'All practices' });
      expect(link).toHaveAttribute('href', '/practices');
      expect(link).not.toHaveClass(MAIN_ACTION_CLASS);
    });
  });

  describe('once a practice has been made', () => {
    it('lists the active runs under "Active" and the completed ones under "Recently completed", each a row', async () => {
      renderHome({
        active_runs: [activeRun('r1', 'First'), activeRun('r2', 'Second')],
        recent_runs: [completedRun('r3', 'Third')],
      });

      const active = await screen.findByRole('list', { name: 'Active' });
      expect(screen.getByRole('heading', { level: 2, name: 'Active' })).toBeInTheDocument();
      expect(
        within(active)
          .getAllByRole('button')
          .map((button) => button.getAttribute('aria-label')),
      ).toEqual(['First', 'Practice First', 'Second', 'Practice Second']);
      expect(
        within(active).getAllByRole('img', { name: '1 passed, 0 failed, 0 retrying, 3 unseen' }),
      ).toHaveLength(2);

      const recent = screen.getByRole('list', { name: 'Recently completed' });
      expect(
        screen.getByRole('heading', { level: 2, name: 'Recently completed' }),
      ).toBeInTheDocument();
      expect(within(recent).getByText('Third')).toBeInTheDocument();
      expect(recent).toHaveTextContent('Deck of Third');
      expect(within(recent).queryByRole('img', { name: /passed/ })).not.toBeInTheDocument();
      expect(screen.queryByText('Your first practice')).not.toBeInTheDocument();
    });

    it('leaves out a section with no run', async () => {
      renderHome({ recent_runs: [completedRun('r3', 'Third')] });

      await screen.findByRole('list', { name: 'Recently completed' });
      expect(screen.queryByRole('heading', { name: 'Active' })).not.toBeInTheDocument();
    });

    it("draws the first active run's play button yellow and every other white", async () => {
      renderHome({
        active_runs: [activeRun('r1', 'First'), activeRun('r2', 'Second')],
        recent_runs: [completedRun('r3', 'Third')],
      });

      expect(await screen.findByRole('button', { name: 'Practice First' })).toHaveClass(
        MAIN_ACTION_CLASS,
      );
      expect(screen.getByRole('button', { name: 'Practice Second' })).not.toHaveClass(
        MAIN_ACTION_CLASS,
      );
      expect(screen.getByRole('button', { name: 'Practice Third' })).not.toHaveClass(
        MAIN_ACTION_CLASS,
      );
    });

    it("draws the first completed run's play button yellow when no run is active", async () => {
      renderHome({ recent_runs: [completedRun('r3', 'Third'), completedRun('r4', 'Fourth')] });

      expect(await screen.findByRole('button', { name: 'Practice Third' })).toHaveClass(
        MAIN_ACTION_CLASS,
      );
      expect(screen.getByRole('button', { name: 'Practice Fourth' })).not.toHaveClass(
        MAIN_ACTION_CLASS,
      );
    });

    it("opens an active run's page from its play button, asking the server nothing", async () => {
      let started = false;
      server.use(
        http.post(`${BASE}/api/practices/:practiceId/runs`, () => {
          started = true;
          return HttpResponse.json({});
        }),
      );
      renderHome({ active_runs: [activeRun('r1', 'First'), activeRun('r2', 'Second')] });

      await userEvent.click(await screen.findByRole('button', { name: 'Practice Second' }));

      expect(screen.getByTestId('location')).toHaveTextContent('/runs/r2');
      expect(started).toBe(false);
    });

    it("starts a completed run's practice again from its play button and opens the new run", async () => {
      let startedPractice: unknown = null;
      server.use(
        http.post(`${BASE}/api/practices/:practiceId/runs`, ({ params }) => {
          startedPractice = params.practiceId;
          return HttpResponse.json({ id: 'new-run' });
        }),
      );
      renderHome({ recent_runs: [completedRun('r3', 'Third')] });

      await userEvent.click(await screen.findByRole('button', { name: 'Practice Third' }));

      await waitFor(() =>
        expect(screen.getByTestId('location')).toHaveTextContent('/runs/new-run'),
      );
      expect(startedPractice).toBe('practice-of-r3');
    });

    it("a guest's play button on a completed run dims the screen and sends nothing", async () => {
      mockSignedOut();
      const writes = recordWrites();
      const dimScreen = vi.fn();
      renderHome({ recent_runs: [completedRun('r3', 'Third')] }, '/', dimScreen);

      await userEvent.click(await screen.findByRole('button', { name: 'Practice Third' }));

      expect(dimScreen).toHaveBeenCalledTimes(1);
      expect(screen.getByTestId('search')).toHaveTextContent(/^$/);
      expect(screen.queryByTestId('location')).not.toBeInTheDocument();
      expect(writes).toEqual([]);
    });

    it.each([
      {
        response: () =>
          HttpResponse.json({ detail: { code: 'no_cards', message: 'x' } }, { status: 400 }),
        sentence:
          "This run would have no cards. Either the practice's decks have no cards, or every card is blank in every field one side shows.",
      },
      {
        response: () => HttpResponse.json({ detail: 'Practice not found' }, { status: 404 }),
        sentence: 'Practice not found.',
      },
    ])('shows a refused start beneath its row alone: $sentence', async ({ response, sentence }) => {
      server.use(http.post(`${BASE}/api/practices/:practiceId/runs`, response));
      renderHome({ recent_runs: [completedRun('r3', 'Third'), completedRun('r4', 'Fourth')] });

      await userEvent.click(await screen.findByRole('button', { name: 'Practice Fourth' }));

      const alert = await screen.findByRole('alert');
      expect(alert).toHaveTextContent(sentence);
      const [, fourth] = within(
        screen.getByRole('list', { name: 'Recently completed' }),
      ).getAllByRole('listitem');
      expect(fourth).toContainElement(alert);
      expect(screen.queryByTestId('location')).not.toBeInTheDocument();
    });

    it('ends with "All practices" in the bar at the foot, opening All practices, and no New practice', async () => {
      renderHome({ active_runs: [activeRun('r1', 'First')] });

      const bar = await screen.findByTestId('form-bar');
      const link = within(bar).getByRole('link', { name: 'All practices' });
      expect(link).toHaveAttribute('href', '/practices');
      expect(link).not.toHaveClass(MAIN_ACTION_CLASS);
      expect(screen.queryByText('New practice')).not.toBeInTheDocument();
    });

    it('holds the bar with no run at all', async () => {
      renderHome({});

      expect(await screen.findByRole('link', { name: 'All practices' })).toBeInTheDocument();
      expect(screen.queryByRole('list')).not.toBeInTheDocument();
    });

    describe("a run's details", () => {
      it('open beneath a row tapped anywhere but its play button, each row on its own, and stand in the address', async () => {
        renderHome({ active_runs: [activeRun('r1', 'First'), activeRun('r2', 'Second')] });

        const first = await screen.findByRole('button', { name: 'First' });
        const second = screen.getByRole('button', { name: 'Second' });
        await userEvent.click(first);
        await userEvent.click(second);

        expect(first).toHaveAttribute('aria-expanded', 'true');
        expect(second).toHaveAttribute('aria-expanded', 'true');
        expect(screen.getByTestId('search')).toHaveTextContent('?open=r1&open=r2');
        const firstItem = within(screen.getByRole('list', { name: 'Active' })).getAllByRole(
          'listitem',
        )[0]!;
        expect(firstItem).toHaveTextContent('1 passed0 failed0 retrying3 unseen');

        await userEvent.click(within(firstItem).getByRole('button', { name: 'Hide' }));
        expect(first).toHaveAttribute('aria-expanded', 'false');
        expect(second).toHaveAttribute('aria-expanded', 'true');
        expect(screen.getByTestId('search')).toHaveTextContent('?open=r2');
      });

      it('open from the address, a run Home does not show being ignored', async () => {
        renderHome(
          { active_runs: [activeRun('r1', 'First'), activeRun('r2', 'Second')] },
          '/?open=r2&open=gone',
        );

        expect(await screen.findByRole('button', { name: 'Second' })).toHaveAttribute(
          'aria-expanded',
          'true',
        );
        expect(screen.getByRole('button', { name: 'First' })).toHaveAttribute(
          'aria-expanded',
          'false',
        );
        expect(screen.getAllByRole('button', { name: 'Hide' })).toHaveLength(1);
      });

      it('of a completed run count its kinds of change from its breakdown, read only once it is open', async () => {
        const read: string[] = [];
        server.use(
          http.get(`${BASE}/api/runs/:runId/breakdown`, ({ params }) => {
            read.push(params.runId as string);
            return HttpResponse.json({
              total_cards: 4,
              cards: [
                breakdownCard('c1', 'up'),
                breakdownCard('c2', 'up'),
                breakdownCard('c3', 'down_a_lot'),
                breakdownCard('c4', 'no_change'),
              ],
            });
          }),
        );
        renderHome({ recent_runs: [completedRun('r3', 'Third'), completedRun('r4', 'Fourth')] });

        await userEvent.click(await screen.findByRole('button', { name: 'Fourth' }));

        expect(screen.getByText('1 of 4 cards')).toBeInTheDocument();
        expect(await screen.findByRole('img', { name: '2 up' })).toHaveTextContent('2');
        expect(screen.getByRole('img', { name: '0 up a lot' })).toBeInTheDocument();
        expect(screen.getByRole('img', { name: '1 no change' })).toBeInTheDocument();
        expect(screen.getByRole('img', { name: '0 down' })).toBeInTheDocument();
        expect(screen.getByRole('img', { name: '1 down a lot' })).toBeInTheDocument();
        expect(read).toEqual(['r4']);
      });

      it('of a completed run say "Could not load this run." when its breakdown fails', async () => {
        server.use(
          http.get(`${BASE}/api/runs/:runId/breakdown`, () =>
            HttpResponse.json({}, { status: 500 }),
          ),
        );
        renderHome({ recent_runs: [completedRun('r3', 'Third')] }, '/?open=r3');

        expect(await screen.findByRole('alert')).toHaveTextContent('Could not load this run.');
        expect(screen.getByText('1 of 4 cards')).toBeInTheDocument();
      });
    });

    it('says nothing of when anything happened or that anything is waiting', async () => {
      const { container } = renderHome({
        active_runs: [activeRun('r1', 'First')],
        recent_runs: [completedRun('r3', 'Third')],
      });

      await screen.findByRole('link', { name: 'All practices' });
      expect(container.textContent).not.toMatch(/\bago\b|\bdue\b|coming soon/i);
    });
  });

  it('shows the failure sentence when the read fails', async () => {
    server.use(http.get(`${BASE}/api/home`, () => HttpResponse.json({}, { status: 500 })));
    renderWithProviders(<HomePage />);

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not load Home.');
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
  });
});
