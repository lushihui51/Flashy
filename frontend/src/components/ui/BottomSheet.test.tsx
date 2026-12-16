// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { useEffect, useRef, useState } from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react';
import BottomSheet from 'src/components/ui/BottomSheet';
import { GuestScrimContext } from 'src/lib/viewer';

let setDimmed: (dimmed: boolean) => void;

/** An open sheet over a page, with "Log in" beside it and the screen dimmed or not; `setDimmed`
 * brings the screen back as `GuestScrim` would. */
function Harness({ startsDimmed }: { startsDimmed: boolean }) {
  const [open, setOpen] = useState(true);
  const [dimmed, set] = useState(startsDimmed);
  useEffect(() => {
    setDimmed = set;
  }, []);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const logIn = useRef<HTMLButtonElement>(null);
  return (
    <GuestScrimContext.Provider value={{ dimmed, dimScreen: () => {}, logIn }}>
      <button ref={logIn} type="button">
        Log in
      </button>
      <p>the page</p>
      <BottomSheet open={open} onClose={() => setOpen(false)} triggerRef={triggerRef} ariaLabel="New">
        <button type="button">New deck</button>
      </BottomSheet>
    </GuestScrimContext.Provider>
  );
}

const sheet = () => screen.queryByRole('dialog', { name: 'New' });
/** Waits for what Radix puts off to the next task: its listening, and its answer to a click. */
const nextTask = () => act(() => new Promise((resolve) => setTimeout(resolve, 5)));

async function renderSheet(startsDimmed: boolean) {
  render(<Harness startsDimmed={startsDimmed} />);
  await nextTask();
  expect(sheet()).toBeInTheDocument();
}

/** A whole press: `whilePressed` runs between its start and the click that ends it. */
async function press(element: Element, pointerType: string, whilePressed = () => {}) {
  fireEvent.pointerDown(element, { pointerType, button: 0 });
  act(whilePressed);
  fireEvent.pointerUp(element, { pointerType, button: 0 });
  fireEvent.click(element);
  await nextTask();
}


describe('BottomSheet', () => {
  it.each(['mouse', 'touch'])('closes on a press outside it by %s', async (pointerType) => {
    await renderSheet(false);

    await press(screen.getByText('the page'), pointerType);

    expect(sheet()).not.toBeInTheDocument();
  });

  it('closes on Escape', async () => {
    await renderSheet(false);

    fireEvent.keyDown(document.body, { key: 'Escape' });

    expect(sheet()).not.toBeInTheDocument();
  });

  it('closes on neither while the screen is dimmed, and on each again once it is brought back', async () => {
    await renderSheet(true);

    fireEvent.keyDown(document.body, { key: 'Escape' });
    expect(sheet()).toBeInTheDocument();
    await press(screen.getByText('the page'), 'mouse');
    expect(sheet()).toBeInTheDocument();

    act(() => setDimmed(false));
    await press(screen.getByText('the page'), 'mouse');
    expect(sheet()).not.toBeInTheDocument();
  });

  it.each(['mouse', 'touch'])(
    'stays open at the click of a press by %s that began while the screen was dimmed and brought it back',
    async (pointerType) => {
      await renderSheet(true);

      await press(screen.getByText('the page'), pointerType, () => setDimmed(false));
      expect(sheet()).toBeInTheDocument();

      await press(screen.getByText('the page'), pointerType);
      expect(sheet()).not.toBeInTheDocument();
    },
  );

  it('closes as a press on "Log in" begins while the screen is dimmed, before its click', async () => {
    await renderSheet(true);

    fireEvent.pointerDown(screen.getByText('Log in'), { pointerType: 'mouse', button: 0 });

    expect(sheet()).not.toBeInTheDocument();
    expect(document.body.style.pointerEvents).not.toBe('none');
  });

  it('stays open on a press on what it holds', async () => {
    await renderSheet(true);
    await press(screen.getByRole('button', { name: 'New deck' }), 'mouse');
    act(() => setDimmed(false));
    await press(screen.getByRole('button', { name: 'New deck' }), 'mouse');

    expect(sheet()).toBeInTheDocument();
  });
});
