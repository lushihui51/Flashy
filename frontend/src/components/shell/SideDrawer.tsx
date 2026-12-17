import { type RefObject } from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import { Link, useLocation, useMatch } from 'react-router-dom';
import { FOOT_NAV_ITEMS, NAV_ITEMS, type NavItem } from 'src/components/shell/navItems';

type SideDrawerProps = {
  open: boolean;
  onClose: () => void;
  /** The hamburger button, so focus returns to it on close (P1's TopBar
   * is a sibling of this component, not a Radix `Dialog.Trigger`, so Radix's
   * built-in return-focus-to-trigger doesn't apply — this does it manually). */
  triggerRef: RefObject<HTMLButtonElement | null>;
};

/** One block of the menu, drawn pressed and marked as the current page wherever its item is the
 * open page's; following it closes the menu through `onClose`. */
function NavBlock({ item, onClose }: { item: NavItem; onClose: () => void }) {
  const { label, to, icon: Icon, end, alsoAt } = item;
  const { pathname } = useLocation();
  const atAlso = alsoAt?.includes(pathname) ?? false;
  const isOpen = useMatch({ path: to, end: end ?? false }) !== null || atAlso;
  return (
    <Link
      to={to}
      // From another address of the same page, the block swaps the page's entry in the history as
      // its own switch does, so back still leaves the page in one press. Elsewhere `undefined`
      // keeps the link's own choice, which replaces only when it leads to the address already open.
      replace={atAlso || undefined}
      onClick={onClose}
      aria-current={isOpen ? 'page' : undefined}
      className={`tappable flex h-12 items-center gap-3 rounded-2xl px-4 text-body font-semibold ${
        isOpen
          ? 'tappable-pressed bg-(--color-ink) text-(--color-surface)'
          : 'bg-(--color-surface) text-(--color-ink)'
      }`}
    >
      <Icon aria-hidden="true" className="h-5 w-5" />
      {label}
    </Link>
  );
}

/** The menu's links, one block each. */
function NavList({ items, onClose }: { items: NavItem[]; onClose: () => void }) {
  return (
    <ul className="flex flex-col gap-3">
      {items.map((item) => (
        <li key={item.to}>
          <NavBlock item={item} onClose={onClose} />
        </li>
      ))}
    </ul>
  );
}

// Real top bar stays visible above the drawer (z-40 in AppShell vs. z-20/30
// here) instead of repeating the hamburger+logo inside the drawer — the
// hamburger already becomes the close control per its aria-label.
export default function SideDrawer({ open, onClose, triggerRef }: SideDrawerProps) {
  return (
    <Dialog.Root
      open={open}
      onOpenChange={(next) => {
        if (!next) onClose();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay data-testid="scrim" className="fixed inset-0 z-20 dimming" />
        <Dialog.Content
          id="side-drawer"
          aria-label="Main menu"
          aria-modal="true"
          onCloseAutoFocus={(event) => {
            event.preventDefault();
            triggerRef.current?.focus();
          }}
          onPointerDownOutside={(event) => {
            // Let the (still-visible, but pointer-events-blocked-by-default)
            // hamburger's own onClick handle the close, instead of Radix's
            // outside-pointerdown dismiss racing with it.
            if (triggerRef.current?.contains(event.target as Node)) {
              event.preventDefault();
            }
          }}
          className="fixed inset-y-0 left-column z-30 flex w-72 max-w-[80vw] flex-col gap-1 bg-(--color-surface) p-3 pt-[calc(var(--app-header-height)+0.75rem)] focus:outline-none"
        >
          <nav className="flex flex-1 flex-col">
            <NavList items={NAV_ITEMS} onClose={onClose} />
            <div className="mt-auto border-t border-(--color-line) pt-3">
              <NavList items={FOOT_NAV_ITEMS} onClose={onClose} />
            </div>
          </nav>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
