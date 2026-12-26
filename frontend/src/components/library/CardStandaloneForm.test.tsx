// @vitest-environment jsdom
import { describe, it, expect, vi, beforeEach, afterEach, onTestFinished } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { server } from 'src/test/server';
import { renderWithProviders } from 'src/test/testUtils';
import { mockSignedOut } from 'src/test/mocks/clerk';
import { GuestScrimContext } from 'src/lib/viewer';
import CardStandaloneForm from 'src/components/library/CardStandaloneForm';

// Every call the form makes to leave, passed on to the real leave, which under a memory
// router replaces the form's entry.
const leaveCalls = vi.hoisted(() => vi.fn());
vi.mock('src/lib/leaveForm', async (importOriginal) => {
  const actual = await importOriginal<typeof import('src/lib/leaveForm')>();
  return {
    useLeaveForm: () => {
      const leave = actual.useLeaveForm();
      return (...args: Parameters<typeof leave>) => {
        leaveCalls(...args);
        return leave(...args);
      };
    },
  };
});

const BASE = 'http://localhost:8000';

const decks = [
  {
    id: 'd1',
    name: 'French Vocab',
    created_at: '',
    card_count: 1,
    readiness: 0.5,
    field_names: ['Front', 'Back'],
  },
  {
    id: 'd2',
    name: 'Spanish Vocab',
    created_at: '',
    card_count: 0,
    readiness: null,
    field_names: ['Word'],
  },
];

const deckD1 = {
  id: 'd1',
  name: 'French Vocab',
  created_at: '',
  readiness: null,
  field_defs: [
    { id: 'f1', name: 'Front', type: 'text', position: 0 },
    { id: 'f2', name: 'Back', type: 'text', position: 1 },
  ],
  cards: [],
};
const deckD2 = {
  id: 'd2',
  name: 'Spanish Vocab',
  created_at: '',
  readiness: null,
  field_defs: [{ id: 'g1', name: 'Word', type: 'text', position: 0 }],
  cards: [],
};

const card1 = {
  id: 'c1',
  deck_id: 'd1',
  created_at: '',
  values: { f1: 'Bonjour', f2: 'Hello' },
};

function mockAll() {
  server.use(
    http.get(`${BASE}/api/decks`, () => HttpResponse.json(decks)),
    http.get(`${BASE}/api/decks/:id`, ({ params }) => {
      const data = params.id === 'd2' ? deckD2 : deckD1;
      return HttpResponse.json(data);
    }),
    http.get(`${BASE}/api/cards/:id`, () => HttpResponse.json(card1)),
  );
}

function LocationProbe() {
  const location = useLocation();
  return (
    <span
      data-testid="location"
      data-state={JSON.stringify(location.state)}
      data-search={location.search}
    >
      {location.pathname}
    </span>
  );
}

function renderForm(
  initialPath: string | { pathname: string; search?: string; state?: unknown },
  dimScreen: () => void = () => {},
) {
  return renderWithProviders(
    <GuestScrimContext.Provider value={{ dimmed: false, dimScreen, logIn: { current: null } }}>
      <Routes>
        <Route path="/cards/new" element={<CardStandaloneForm mode="create" />} />
        <Route path="/cards/:cardId/edit" element={<CardStandaloneForm mode="edit" />} />
        <Route path="/decks/:deckId" element={<LocationProbe />} />
        <Route path="/library" element={<LocationProbe />} />
        <Route path="/decks/new" element={<LocationProbe />} />
        <Route path="/opener" element={<LocationProbe />} />
      </Routes>
    </GuestScrimContext.Provider>,
    [initialPath],
  );
}

/** The method and path of every request sent from here to the test's end. */
function recordRequests(): string[] {
  const requests: string[] = [];
  const record = ({ request }: { request: Request }) => {
    requests.push(`${request.method} ${new URL(request.url).pathname}`);
  };
  server.events.on('request:start', record);
  onTestFinished(() => {
    server.events.removeListener('request:start', record);
  });
  return requests;
}

let consoleError: ReturnType<typeof vi.spyOn>;
beforeEach(() => {
  consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
  leaveCalls.mockClear();
});
afterEach(() => {
  consoleError.mockRestore();
  server.resetHandlers();
});

// Each address is asked for alone or not at all, so a landing on the deck's page shows the
// other address did not stand in for it.
describe.each([
  { mode: 'create', pathname: '/cards/new', leaveLabel: 'Create' },
  { mode: 'edit', pathname: '/cards/c1/edit', leaveLabel: 'Save' },
])('CardStandaloneForm — return addresses, $mode', ({ pathname, leaveLabel }) => {
  beforeEach(() => {
    mockAll();
    server.use(
      http.post(`${BASE}/api/cards`, () =>
        HttpResponse.json(
          { id: 'new-card', deck_id: 'd1', created_at: '', values: {} },
          { status: 201 },
        ),
      ),
    );
  });

  const open = async (search: string) => {
    renderForm({ pathname, search, state: { deckId: 'd1' } });
    await screen.findByRole('textbox', { name: '[Front]' });
  };

  it.each([
    { given: 'cancelTo alone', search: '?cancelTo=%2Fopener', cancel: '/opener' },
    { given: 'returnTo alone', search: '?returnTo=%2Fopener', cancel: '/decks/d1' },
    { given: 'neither', search: '', cancel: '/decks/d1' },
  ])('with $given, Cancel lands on $cancel', async ({ search, cancel }) => {
    const user = userEvent.setup();
    await open(search);

    await user.click(screen.getByRole('button', { name: 'Cancel' }));

    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe(cancel));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith(cancel);
  });

  it.each([
    { given: 'cancelTo alone', search: '?cancelTo=%2Fopener', save: '/decks/d1' },
    { given: 'returnTo alone', search: '?returnTo=%2Fopener', save: '/opener' },
    { given: 'neither', search: '', save: '/decks/d1' },
  ])(`with $given, ${leaveLabel} lands on $save`, async ({ search, save }) => {
    const user = userEvent.setup();
    await open(search);

    await user.click(screen.getByRole('button', { name: leaveLabel }));

    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe(save));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith(save);
  });

  it('a confirmed Cancel lands on cancelTo', async () => {
    const user = userEvent.setup();
    await open('?cancelTo=%2Fopener&returnTo=%2Fother');

    await user.type(screen.getByRole('textbox', { name: '[Front]' }), 'x');
    await user.click(screen.getByRole('button', { name: 'Cancel' }));
    await user.click(await screen.findByRole('button', { name: 'Discard' }));

    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/opener'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/opener');
  });
});

describe('CardStandaloneForm — the heading and the bar', () => {
  it.each([
    { path: '/cards/new', heading: 'New card', leaveLabel: 'Create' },
    { path: '/cards/c1/edit', heading: 'Edit card', leaveLabel: 'Save' },
  ])(
    '$heading has its heading outside the bar, and Cancel and $leaveLabel in it',
    async ({ path, heading, leaveLabel }) => {
      mockAll();
      renderForm(path);

      const title = await screen.findByRole('heading', { name: heading });
      expect(title.closest('[data-reveal-clear]')).toBeNull();
      const bar = within(screen.getByTestId('form-bar'));
      expect(bar.getByRole('button', { name: 'Cancel' })).toBeInTheDocument();
      expect(bar.getByRole('button', { name: leaveLabel })).toBeInTheDocument();
    },
  );

  it('a failed Save puts its sentence in the bar', async () => {
    mockAll();
    server.use(
      http.patch(`${BASE}/api/cards/:id`, () =>
        HttpResponse.json({ detail: 'boom' }, { status: 500 }),
      ),
    );
    const user = userEvent.setup();
    renderForm('/cards/c1/edit');

    await user.type(await screen.findByRole('textbox', { name: '[Front]' }), '!');
    await user.click(screen.getByRole('button', { name: 'Save' }));

    const bar = within(screen.getByTestId('form-bar'));
    expect(await bar.findByRole('alert')).toHaveTextContent(
      'Flashy is having trouble right now. Try again in a moment.',
    );
  });
});

describe('CardStandaloneForm — create mode', () => {
  it("each deck's row in the picker reads its name alone", async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(await screen.findByPlaceholderText('Deck'));
    const row = (await screen.findByText('French Vocab')).closest('[role="option"]') as HTMLElement;
    expect(row).toHaveTextContent(/^French Vocab$/);
  });

  it('with no decks yet, the picker still offers "New deck…" and leads to deck creation', async () => {
    server.use(http.get(`${BASE}/api/decks`, () => HttpResponse.json([])));
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(screen.getByRole('combobox'));
    await user.click(await screen.findByRole('option', { name: /New deck…/ }));

    // Both addresses ride the URL, not state — decoded via URLSearchParams, not compared
    // as an encoded string literal.
    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('/decks/new'));
    expect(screen.getByTestId('location')).toHaveAttribute('data-state', 'null');
    const locationEl = screen.getByTestId('location');
    const params = new URLSearchParams(locationEl.dataset.search);
    expect(params.get('cancelTo')).toBe('/cards/new');
    expect(params.get('returnTo')).toBe('/cards/new');
    // Opening New deck from inside this form is not leaving it.
    expect(leaveCalls).not.toHaveBeenCalled();
  });

  it("a new deck's id arriving at the form already open chooses that deck", async () => {
    mockAll();
    const user = userEvent.setup();
    // Stands in for New deck's Create, which replaces this form's entry with the new
    // deck's id after the form has mounted.
    function ArriveWithNewDeck() {
      const navigate = useNavigate();
      return (
        <button
          type="button"
          onClick={() => navigate('/cards/new', { replace: true, state: { deckId: 'd1' } })}
        >
          Arrive
        </button>
      );
    }
    renderWithProviders(
      <>
        <ArriveWithNewDeck />
        <Routes>
          <Route path="/cards/new" element={<CardStandaloneForm mode="create" />} />
        </Routes>
      </>,
      ['/cards/new'],
    );
    expect(await screen.findByRole('combobox')).toHaveValue('');

    await user.click(screen.getByRole('button', { name: 'Arrive' }));

    await waitFor(() => expect(screen.getByRole('combobox')).toHaveValue('French Vocab'));
    expect(await screen.findByRole('textbox', { name: '[Front]' })).toBeInTheDocument();
  });

  it('deck is preselected but still an editable combobox when opened with a deckId in location state', async () => {
    mockAll();
    renderForm({ pathname: '/cards/new', state: { deckId: 'd1' } });

    expect(await screen.findByRole('combobox')).toHaveValue('French Vocab');
    expect(await screen.findByRole('textbox', { name: '[Front]' })).toBeInTheDocument();
  });

  it('Create reads not ready until a deck is chosen', async () => {
    mockAll();
    renderForm('/cards/new');

    await screen.findByPlaceholderText('Deck');
    const create = screen.getByRole('button', { name: 'Create' });
    expect(create).toHaveAttribute('aria-disabled', 'true');
    expect(create).toBeEnabled();
  });

  it('a tap on Create with no deck chosen posts nothing, says so under the picker and moves the page once', async () => {
    mockAll();
    let posted = false;
    server.use(
      http.post(`${BASE}/api/cards`, () => {
        posted = true;
        return HttpResponse.json(card1);
      }),
    );
    const scrollBy = vi.spyOn(window, 'scrollBy');
    const user = userEvent.setup();
    renderForm('/cards/new');

    const picker = await screen.findByPlaceholderText('Deck');
    await user.click(screen.getByRole('button', { name: 'Create' }));

    const sentence = await screen.findByText('Choose a deck to create a card.');
    expect(sentence).toHaveAttribute('role', 'alert');
    expect(picker.compareDocumentPosition(sentence)).toBe(Node.DOCUMENT_POSITION_FOLLOWING);
    expect(posted).toBe(false);
    expect(scrollBy).toHaveBeenCalledTimes(1);
    scrollBy.mockRestore();
  });

  it('choosing a deck clears the sentence', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await screen.findByPlaceholderText('Deck');
    await user.click(screen.getByRole('button', { name: 'Create' }));
    await screen.findByText('Choose a deck to create a card.');

    await user.click(screen.getByRole('combobox'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));

    expect(screen.queryByText('Choose a deck to create a card.')).not.toBeInTheDocument();
  });

  it('a tap on Create while the chosen deck\'s fields load says nothing and moves nothing', async () => {
    mockAll();
    server.use(http.get(`${BASE}/api/decks/:id`, () => new Promise<Response>(() => {})));
    const scrollBy = vi.spyOn(window, 'scrollBy');
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(await screen.findByRole('combobox'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));
    await user.click(screen.getByRole('button', { name: 'Create' }));

    expect(screen.queryByText('Choose a deck to create a card.')).not.toBeInTheDocument();
    expect(scrollBy).not.toHaveBeenCalled();
    scrollBy.mockRestore();
  });

  it('picking a deck loads its fields; typing values and saving creates the card and navigates to the deck', async () => {
    mockAll();
    server.use(
      http.post(`${BASE}/api/cards`, async ({ request }) => {
        const body = (await request.json()) as { deck_id: string; values: Record<string, string> };
        expect(body.deck_id).toBe('d1');
        expect(body.values).toEqual({ f1: 'Bonjour', f2: 'Hello' });
        return HttpResponse.json(
          { id: 'new-card', deck_id: 'd1', created_at: '', values: body.values },
          { status: 201 },
        );
      }),
    );
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));

    await user.type(await screen.findByRole('textbox', { name: '[Front]' }), 'Bonjour');
    await user.type(screen.getByRole('textbox', { name: '[Back]' }), 'Hello');
    await user.click(screen.getByRole('button', { name: 'Create' }));

    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('/decks/d1'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/decks/d1');
  });

  it('changing deck after typing values prompts a confirm; confirming clears the form', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));
    await user.type(await screen.findByRole('textbox', { name: '[Front]' }), 'Bonjour');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck Spanish Vocab/ }));

    expect(await screen.findByText('Change deck?')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Continue' }));

    expect(await screen.findByRole('textbox', { name: '[Word]' })).toHaveValue('');
  });

  it('changing deck after typing values, then cancelling, reverts to the original deck with values intact', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));
    await user.type(await screen.findByRole('textbox', { name: '[Front]' }), 'Bonjour');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck Spanish Vocab/ }));

    expect(await screen.findByText('Change deck?')).toBeInTheDocument();
    const dialogs = screen.getAllByRole('button', { name: 'Cancel' });
    await user.click(dialogs[dialogs.length - 1]!);

    expect(await screen.findByPlaceholderText('Deck')).toHaveValue('French Vocab');
    expect(screen.getByRole('textbox', { name: '[Front]' })).toHaveValue('Bonjour');
  });

  it('changing deck with no typed values switches immediately, no confirm', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck French Vocab/ }));
    await user.click(screen.getByPlaceholderText('Deck'));
    await user.click(await screen.findByRole('option', { name: /^Deck Spanish Vocab/ }));

    expect(screen.queryByText('Change deck?')).not.toBeInTheDocument();
    expect(await screen.findByRole('textbox', { name: '[Word]' })).toBeInTheDocument();
  });

  it('with values typed, New deck… asks before clearing them, and Cancel keeps them', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm({ pathname: '/cards/new', state: { deckId: 'd1' } });

    await user.type(await screen.findByRole('textbox', { name: '[Front]' }), 'Bonjour');
    await user.click(screen.getByRole('combobox'));
    await user.click(await screen.findByRole('option', { name: /New deck…/ }));

    expect(await screen.findByText('Create a new deck?')).toBeInTheDocument();
    const cancels = screen.getAllByRole('button', { name: 'Cancel' });
    await user.click(cancels[cancels.length - 1]!);
    expect(screen.getByRole('textbox', { name: '[Front]' })).toHaveValue('Bonjour');
    expect(screen.queryByTestId('location')).not.toBeInTheDocument();

    await user.click(screen.getByRole('combobox'));
    await user.click(await screen.findByRole('option', { name: /New deck…/ }));
    await user.click(await screen.findByRole('button', { name: 'Continue' }));

    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/decks/new'));
  });

  it('Cancel with no changes navigates back to /library when no deck is chosen', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new');

    await screen.findByPlaceholderText('Deck');
    await user.click(screen.getByRole('button', { name: 'Cancel' }));

    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('/library'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/library');
  });

  it('with returnTo alone and no deck chosen, Cancel lands on /library', async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/new?returnTo=%2Fopener');

    await screen.findByPlaceholderText('Deck');
    await user.click(screen.getByRole('button', { name: 'Cancel' }));

    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/library'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/library');
  });

  it('an unsupported field type renders read-only and does not crash', async () => {
    server.use(
      http.get(`${BASE}/api/decks`, () => HttpResponse.json(decks)),
      http.get(`${BASE}/api/decks/:id`, () =>
        HttpResponse.json({
          ...deckD1,
          field_defs: [
            { id: 'f1', name: 'Front', type: 'text', position: 0 },
            { id: 'f3', name: 'Diagram', type: 'image', position: 1 },
          ],
        }),
      ),
    );
    renderForm({ pathname: '/cards/new', state: { deckId: 'd1' } });

    const input = await screen.findByRole('textbox', { name: /^\[Diagram\]/ });
    expect(input).toHaveAttribute('readonly');
    expect(screen.getByText('Unsupported field type')).toBeInTheDocument();
    expect(consoleError).not.toHaveBeenCalled();
  });
});

describe('CardStandaloneForm — edit mode', () => {
  it('prefills from the existing card, with the deck locked', async () => {
    mockAll();
    renderForm('/cards/c1/edit');

    expect(await screen.findByText('French Vocab')).toBeInTheDocument();
    expect(screen.queryByPlaceholderText('Deck')).not.toBeInTheDocument();
    expect(await screen.findByRole('textbox', { name: '[Front]' })).toHaveValue('Bonjour');
    expect(screen.getByRole('textbox', { name: '[Back]' })).toHaveValue('Hello');
  });

  it('sends only the changed field on submit and navigates back to the deck', async () => {
    mockAll();
    server.use(
      http.patch(`${BASE}/api/cards/:id`, async ({ request }) => {
        const body = (await request.json()) as { values: Record<string, string> };
        expect(body.values).toEqual({ f2: 'Salut' });
        return HttpResponse.json({ ...card1, values: { f1: 'Bonjour', f2: 'Salut' } });
      }),
    );
    const user = userEvent.setup();
    renderForm('/cards/c1/edit');

    const back = await screen.findByRole('textbox', { name: '[Back]' });
    await user.clear(back);
    await user.type(back, 'Salut');
    await user.click(screen.getByRole('button', { name: 'Save' }));

    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('/decks/d1'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/decks/d1');
  });

  it("Delete card confirms, then deletes, navigates back to the deck, and the card's address no longer shows it", async () => {
    mockAll();
    let deleted = false;
    // Holds the read of the deleted card open, so whatever the form shows before the answer
    // can be seen.
    let answerTheRead = () => {};
    const answered = new Promise<void>((resolve) => {
      answerTheRead = resolve;
    });
    server.use(
      http.delete(`${BASE}/api/cards/:id`, () => {
        deleted = true;
        return new HttpResponse(null, { status: 204 });
      }),
      http.get(`${BASE}/api/cards/:id`, async () => {
        if (!deleted) return HttpResponse.json(card1);
        await answered;
        return HttpResponse.json({ detail: 'Card not found' }, { status: 404 });
      }),
    );
    // Stands in for whatever leads the user back to the deleted card's address, such as an old link.
    function OpenTheCardAgain() {
      const navigate = useNavigate();
      return (
        <button type="button" onClick={() => void navigate('/cards/c1/edit')}>
          Open the card again
        </button>
      );
    }
    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/cards/:cardId/edit" element={<CardStandaloneForm mode="edit" />} />
        <Route
          path="/decks/:deckId"
          element={
            <>
              <LocationProbe />
              <OpenTheCardAgain />
            </>
          }
        />
      </Routes>,
      ['/cards/c1/edit'],
    );

    await user.click(await screen.findByRole('button', { name: 'Delete card' }));
    expect(await screen.findByText('Delete card?')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Delete' }));

    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('/decks/d1'));
    expect(deleted).toBe(true);
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/decks/d1');

    await user.click(screen.getByRole('button', { name: 'Open the card again' }));
    expect(screen.queryByDisplayValue('Bonjour')).not.toBeInTheDocument();
    answerTheRead();
    expect(await screen.findByText('Card not found.')).toBeInTheDocument();
    expect(screen.queryByDisplayValue('Bonjour')).not.toBeInTheDocument();
  });

  it('a failed Delete card says why in the bar, closes its question and stays on the card', async () => {
    mockAll();
    server.use(
      http.delete(`${BASE}/api/cards/:id`, () =>
        HttpResponse.json({ detail: 'boom' }, { status: 500 }),
      ),
    );
    const user = userEvent.setup();
    renderForm('/cards/c1/edit');

    await user.click(await screen.findByRole('button', { name: 'Delete card' }));
    await user.click(await screen.findByRole('button', { name: 'Delete' }));

    expect(await within(screen.getByTestId('form-bar')).findByRole('alert')).toHaveTextContent(
      'Flashy is having trouble right now. Try again in a moment.',
    );
    expect(screen.queryByText('Delete card?')).not.toBeInTheDocument();
    expect(screen.getByRole('textbox', { name: '[Front]' })).toHaveValue('Bonjour');
    expect(leaveCalls).not.toHaveBeenCalled();
  });

  it("Cancel on either of the form's questions closes it and changes nothing", async () => {
    mockAll();
    const user = userEvent.setup();
    renderForm('/cards/c1/edit');
    const requests = recordRequests();
    const front = await screen.findByRole('textbox', { name: '[Front]' });
    const cancelTheQuestion = async () => {
      const cancels = screen.getAllByRole('button', { name: 'Cancel' });
      await user.click(cancels[cancels.length - 1]!);
    };

    await user.type(front, '!');
    await user.click(screen.getByRole('button', { name: 'Cancel' }));
    expect(await screen.findByText('Discard this card?')).toBeInTheDocument();
    await cancelTheQuestion();
    expect(screen.queryByText('Discard this card?')).not.toBeInTheDocument();
    expect(front).toHaveValue('Bonjour!');

    await user.click(screen.getByRole('button', { name: 'Delete card' }));
    expect(await screen.findByText('Delete card?')).toBeInTheDocument();
    await cancelTheQuestion();
    expect(screen.queryByText('Delete card?')).not.toBeInTheDocument();

    expect(requests.filter((request) => !request.startsWith('GET'))).toEqual([]);
    expect(leaveCalls).not.toHaveBeenCalled();
  });

  it('shows a not-found message instead of crashing for a missing card', async () => {
    server.use(
      http.get(`${BASE}/api/decks`, () => HttpResponse.json(decks)),
      http.get(`${BASE}/api/cards/:id`, () =>
        HttpResponse.json({ detail: 'Card not found' }, { status: 404 }),
      ),
    );
    renderForm('/cards/nope/edit');

    expect(await screen.findByText('Card not found.')).toBeInTheDocument();
  });

  it('a load failure other than 404 says it could not load, not that it was not found', async () => {
    server.use(http.get(`${BASE}/api/decks`, () => HttpResponse.json(decks)));
    server.use(
      http.get(`${BASE}/api/cards/:id`, () =>
        HttpResponse.json({ detail: 'boom' }, { status: 500 }),
      ),
    );
    renderForm('/cards/c1/edit');

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not load this card.');
    expect(screen.queryByText('Card not found.')).not.toBeInTheDocument();
  });
});

describe('CardStandaloneForm — a guest', () => {
  beforeEach(() => {
    mockSignedOut();
    mockAll();
  });

  it("a guest's Edit card is read only, with Done alone, and a press on a field dims the screen", async () => {
    const dimScreen = vi.fn();
    const user = userEvent.setup();
    const { container } = renderForm('/cards/c1/edit', dimScreen);
    const front = await screen.findByRole('textbox', { name: '[Front]' });
    const requests = recordRequests();

    for (const input of screen.getAllByRole('textbox')) expect(input).toHaveAttribute('readonly');
    expect(screen.getByRole('button', { name: 'Delete card' })).toHaveAttribute(
      'aria-disabled',
      'true',
    );
    expect(container.querySelectorAll(':disabled')).toHaveLength(0);
    const bar = within(screen.getByTestId('form-bar'));
    expect(bar.getAllByRole('button').map((b) => b.textContent)).toEqual(['Done']);

    await user.click(front);
    expect(dimScreen).toHaveBeenCalledTimes(1);
    await user.type(front, 'x{Enter}', { skipClick: true });
    expect(front).toHaveValue('Bonjour');
    expect(requests).toEqual([]);

    await user.click(bar.getByRole('button', { name: 'Done' }));
    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/decks/d1'));
    expect(leaveCalls).toHaveBeenCalledExactlyOnceWith('/decks/d1');
  });

  it("a guest's Delete card dims the screen and asks no question", async () => {
    const dimScreen = vi.fn();
    const user = userEvent.setup();
    renderForm('/cards/c1/edit', dimScreen);
    const deleteCard = await screen.findByRole('button', { name: 'Delete card' });
    const requests = recordRequests();

    await user.click(deleteCard);

    expect(dimScreen).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument();
    expect(screen.queryByText('Delete card?')).not.toBeInTheDocument();
    expect(requests).toEqual([]);
  });

  it("a guest's New card holds a greyed deck picker and Done alone", async () => {
    const dimScreen = vi.fn();
    const user = userEvent.setup();
    const { container } = renderForm('/cards/new', dimScreen);
    const picker = await screen.findByRole('combobox');
    await waitFor(() => expect(screen.queryByRole('textbox', { name: '[Front]' })).toBeNull());

    expect(picker).toHaveAttribute('readonly');
    expect(container.querySelectorAll(':disabled')).toHaveLength(0);
    const bar = within(screen.getByTestId('form-bar'));
    expect(bar.getAllByRole('button').map((b) => b.textContent)).toEqual(['Done']);

    await user.click(picker);
    expect(dimScreen).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();

    await user.click(bar.getByRole('button', { name: 'Done' }));
    await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/library'));
  });
});
