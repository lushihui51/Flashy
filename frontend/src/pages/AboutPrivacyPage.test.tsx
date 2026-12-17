// @vitest-environment jsdom
import { describe, it, expect, beforeEach } from 'vitest';
import { act, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { mockSignedOut } from 'src/test/mocks/clerk';
import { appRoutes } from 'src/App';

beforeEach(() => {
  mockSignedOut();
});

function renderAt(entries: string[]) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const router = createMemoryRouter(appRoutes, {
    initialEntries: entries,
    initialIndex: entries.length - 1,
  });
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
  return router;
}

async function findSwitch() {
  const about = await screen.findByRole('link', { name: 'About' });
  const nav = about.closest('nav');
  if (!nav) throw new Error('the switch is not a nav');
  return within(nav);
}

describe('AboutPrivacyPage', () => {
  it('shows the switch above About at /about and above Privacy at /privacy, with the open half marked', async () => {
    const router = renderAt(['/about']);

    for (const [path, open, other, heading] of [
      ['/about', 'About', 'Privacy', 'About Flashy'],
      ['/privacy', 'Privacy', 'About', 'Privacy'],
    ] as const) {
      await act(() => router.navigate(path));
      expect(await screen.findByRole('heading', { level: 1, name: heading })).toBeInTheDocument();

      const halves = await findSwitch();
      expect(halves.getAllByRole('link').map((link) => link.textContent)).toEqual([
        'About',
        'Privacy',
      ]);
      expect(halves.getByRole('link', { name: open })).toHaveAttribute('aria-current', 'page');
      expect(halves.getByRole('link', { name: other })).not.toHaveAttribute('aria-current');
      expect(
        halves
          .getByRole('link', { name: open })
          .compareDocumentPosition(screen.getByRole('heading', { level: 1 })) &
          Node.DOCUMENT_POSITION_FOLLOWING,
      ).toBeTruthy();
    }
  });

  it('keeps focus on the pressed half', async () => {
    const user = userEvent.setup();
    renderAt(['/about']);

    const halves = await findSwitch();
    halves.getByRole('link', { name: 'Privacy' }).focus();
    await user.keyboard('{Enter}');

    expect(await screen.findByRole('heading', { level: 1, name: 'Privacy' })).toBeInTheDocument();
    expect(halves.getByRole('link', { name: 'Privacy' })).toHaveFocus();

    await user.click(halves.getByRole('link', { name: 'About' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'About Flashy' }),
    ).toBeInTheDocument();
    expect(halves.getByRole('link', { name: 'About' })).toHaveFocus();
  });

  it('replaces the history entry at each switch, so back leaves the page', async () => {
    const user = userEvent.setup();
    const router = renderAt(['/nowhere', '/about']);

    const halves = await findSwitch();
    await user.click(halves.getByRole('link', { name: 'Privacy' }));
    await user.click(halves.getByRole('link', { name: 'About' }));
    await user.click(halves.getByRole('link', { name: 'Privacy' }));
    expect(router.state.location.pathname).toBe('/privacy');

    await act(() => router.navigate(-1));

    expect(router.state.location.pathname).toBe('/nowhere');
    expect(await screen.findByText('Page not found.')).toBeInTheDocument();
  });
});
