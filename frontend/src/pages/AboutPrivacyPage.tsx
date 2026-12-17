import type { ReactNode } from 'react';
import { NavLink, Outlet } from 'react-router-dom';

const HALVES = [
  { label: 'About', to: '/about' },
  { label: 'Privacy', to: '/privacy' },
] as const;

/** The frame of About and Privacy: a switch between the two at the top, the open one marked,
 * over the page at the address. */
export default function AboutPrivacyPage(): ReactNode {
  return (
    <>
      <div className="px-4 pt-4 pb-1">
        {/* Each switch replaces the history entry, so back leaves the page rather than stepping
            through the halves. */}
        <nav className="flex gap-1 rounded-full pale-fill p-1">
          {HALVES.map(({ label, to }) => (
            <NavLink
              key={to}
              to={to}
              replace
              className={({ isActive }) =>
                `flex h-9 flex-1 basis-0 items-center justify-center rounded-full text-body leading-5 font-semibold ${
                  isActive ? 'bg-(--color-surface) text-(--color-ink)' : 'text-(--color-aside)'
                }`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
      </div>
      <Outlet />
    </>
  );
}
