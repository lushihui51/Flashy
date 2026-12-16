import { afterAll, afterEach, beforeAll, beforeEach } from 'vitest';
import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { server } from 'src/test/server';
import { mockSignedIn } from 'src/test/mocks/clerk';

// jsdom has no ResizeObserver — @radix-ui/react-popover's Arrow measures its anchor
// via @radix-ui/react-use-size, which needs one to exist at all (it never needs to
// actually fire for these tests, since jsdom performs no real layout).
class ResizeObserverStub {
  observe() {}
  unobserve() {}
  disconnect() {}
}
globalThis.ResizeObserver ??= ResizeObserverStub as unknown as typeof ResizeObserver;

// jsdom does no layout either, so it has no scroll position and answers a scroll with a
// "Not implemented" line; the router's scroll restoration and the reveal after a tab or
// filter change would print one on every page test.
if (typeof window !== 'undefined') {
  window.scrollTo = () => {};
  window.scrollBy = () => {};
  // jsdom has no Element.scrollBy. On <html> it moves the window, as it does in a browser, so a
  // spy on the window sees a reveal of the page and not one of an overlay.
  Element.prototype.scrollBy = () => {};
  document.documentElement.scrollBy = ((x: number, y: number) =>
    window.scrollBy(x, y)) as Element['scrollBy'];
  document.documentElement.setAttribute('data-reveal-scroller', '');

  // jsdom has no pointer capture, which @radix-ui/react-slider takes at a press and asks about at
  // every move and at the release.
  const captured = new WeakMap<Element, number>();
  Element.prototype.setPointerCapture = function (pointerId) {
    captured.set(this, pointerId);
  };
  Element.prototype.hasPointerCapture = function (pointerId) {
    return captured.get(this) === pointerId;
  };
  Element.prototype.releasePointerCapture = function () {
    captured.delete(this);
  };
}

// The API client holds every request until Clerk has loaded; a Clerk that has loaded with
// no session lets a page test's requests leave at once, with no token. It is set before
// each test so one that replaces or deletes it leaves the next test unaffected.
beforeEach(() => {
  if (typeof window !== 'undefined') window.Clerk = { loaded: true, session: null };
});

// Every test reads as a user unless it names another viewer through src/test/mocks/clerk, whose
// mock of @clerk/react this import puts in place for every test file.
beforeEach(() => mockSignedIn());

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }));
afterEach(() => server.resetHandlers());
afterEach(() => cleanup());
afterAll(() => server.close());
