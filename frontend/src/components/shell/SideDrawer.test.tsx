// @vitest-environment jsdom
import { describe, it, expect, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, MemoryRouter, RouterProvider, useLocation } from 'react-router-dom';
import { renderWithRouter } from 'src/test/testUtils';
import SideDrawer from 'src/components/shell/SideDrawer';

const triggerRef = { current: null };

function LocationProbe() {
  const location = useLocation();
  return <span data-testid="location">{location.pathname}</span>;
}

describe('SideDrawer', () => {
  it('renders Home, Your library, All practices, then About & Privacy and Settings at its foot, in order when open', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />);

    const items = screen.getAllByRole('link');
    expect(items.map((item) => item.textContent)).toEqual([
      'Home',
      'Your library',
      'All practices',
      'About & Privacy',
      'Settings',
    ]);
  });

  it('leads About & Privacy to /about', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />);

    expect(screen.getByRole('link', { name: 'About & Privacy' })).toHaveAttribute('href', '/about');
  });

  it('marks About & Privacy as the open page at /about and at /privacy, and no other block', () => {
    for (const address of ['/about', '/privacy']) {
      const { unmount } = renderWithRouter(
        <SideDrawer open onClose={() => {}} triggerRef={triggerRef} />,
        [address],
      );

      const marked = screen
        .getAllByRole('link')
        .filter((link) => link.getAttribute('aria-current') === 'page');
      expect(
        marked.map((link) => link.textContent),
        address,
      ).toEqual(['About & Privacy']);
      unmount();
    }
  });

  it('opens About & Privacy in place of Privacy, and over any other page, so one back leaves it', async () => {
    const user = userEvent.setup();
    for (const [from, entries] of [
      ['/privacy', ['/library', '/privacy']],
      ['/library', ['/library']],
    ] as const) {
      const router = createMemoryRouter(
        [{ path: '*', element: <SideDrawer open onClose={() => {}} triggerRef={triggerRef} /> }],
        { initialEntries: [...entries], initialIndex: entries.length - 1 },
      );
      const { unmount } = render(<RouterProvider router={router} />);

      await user.click(screen.getByRole('link', { name: 'About & Privacy' }));
      expect(router.state.location.pathname, from).toBe('/about');
      await act(() => router.navigate(-1));
      expect(router.state.location.pathname, from).toBe('/library');
      unmount();
    }
  });

  it('leads Settings to /settings', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />);

    expect(screen.getByRole('link', { name: 'Settings' })).toHaveAttribute('href', '/settings');
  });

  it('renders nothing when closed', () => {
    renderWithRouter(<SideDrawer open={false} onClose={() => {}} triggerRef={triggerRef} />);

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('clicking a nav item navigates to its route and calls onClose', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    renderWithRouter(
      <>
        <SideDrawer open onClose={onClose} triggerRef={triggerRef} />
        <LocationProbe />
      </>,
    );

    await user.click(screen.getByRole('link', { name: /your library/i }));

    expect(onClose).toHaveBeenCalledTimes(1);
    expect(screen.getByTestId('location')).toHaveTextContent('/library');
  });

  it('highlights the active item and only the active item', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />, ['/library']);

    expect(screen.getByRole('link', { name: /your library/i })).toHaveAttribute(
      'aria-current',
      'page',
    );
    expect(screen.getByRole('link', { name: /^home/i })).not.toHaveAttribute('aria-current');
  });

  it('calls onClose on Escape', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    renderWithRouter(<SideDrawer open onClose={onClose} triggerRef={triggerRef} />);

    await user.keyboard('{Escape}');

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('calls onClose when the scrim is clicked', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    renderWithRouter(<SideDrawer open onClose={onClose} triggerRef={triggerRef} />);

    await user.click(screen.getByTestId('scrim'));

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('locks body scroll while open and releases it on close', () => {
    const { rerender } = renderWithRouter(
      <SideDrawer open onClose={() => {}} triggerRef={triggerRef} />,
    );
    expect(document.body).toHaveAttribute('data-scroll-locked');

    rerender(
      <MemoryRouter>
        <SideDrawer open={false} onClose={() => {}} triggerRef={triggerRef} />
      </MemoryRouter>,
    );
    expect(document.body).not.toHaveAttribute('data-scroll-locked');
  });

  it('pads its first item from the measured header height', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />);

    expect(screen.getByRole('dialog').className).toContain('var(--app-header-height)');
  });

  it('has dialog semantics with the expected label', () => {
    renderWithRouter(<SideDrawer open onClose={() => {}} triggerRef={triggerRef} />);

    const dialog = screen.getByRole('dialog', { name: 'Main menu' });
    expect(dialog).toHaveAttribute('aria-modal', 'true');
  });
});
