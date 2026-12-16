// @vitest-environment jsdom
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { components } from 'src/api/types';
import StepTrack from 'src/components/settings/StepTrack';

type Step = components['schemas']['AssistantStep'];

const STEPS: { step: Step; word: string; sentence: string }[] = [
  { step: 'read', word: 'Read', sentence: 'Reads your decks and cards.' },
  { step: 'make', word: 'Make', sentence: 'Reads your decks and cards, and makes new ones.' },
  { step: 'change', word: 'Change', sentence: 'Reads, makes and changes your decks and cards.' },
  {
    step: 'delete',
    word: 'Delete',
    sentence: 'Reads, makes, changes and deletes your decks and cards.',
  },
];

function renderTrack(step: Step) {
  const onMove = vi.fn();
  const { container } = render(
    <>
      <span id="name">Claude Code</span>
      <StepTrack step={step} labelledBy="name" onMove={onMove} />
    </>,
  );
  const knob = screen.getByRole('slider');
  return {
    onMove,
    knob,
    /** What the track shows: the spoken word, the filled stops and the one sentence not hidden. */
    shown: () => ({
      word: knob.getAttribute('aria-valuetext'),
      filled: [...container.querySelectorAll('[data-stop][data-filled]')].map((stop) =>
        stop.getAttribute('data-stop'),
      ),
      sentences: [...container.querySelectorAll('p > :not([aria-hidden])')].map(
        (sentence) => sentence.textContent,
      ),
    }),
  };
}

/** Presses, moves and releases on the knob at a place from 0, the first stop, to 3, the last. */
function pointerOn(knob: HTMLElement) {
  // jsdom lays nothing out, so the track is given a width of 300.
  const root = knob.closest<HTMLElement>('[data-orientation]:not([role])')!;
  root.getBoundingClientRect = () => new DOMRect(0, 0, 300, 28);
  const at = (place: number) => ({ pointerId: 1, clientX: place * 100 });
  return {
    press: (place: number) => fireEvent.pointerDown(knob, at(place)),
    move: (place: number) => fireEvent.pointerMove(knob, at(place)),
    release: (place: number) => {
      fireEvent.pointerUp(knob, at(place));
      fireEvent.lostPointerCapture(knob, at(place));
    },
    takeOver: () => fireEvent.lostPointerCapture(knob, at(0)),
  };
}

describe('StepTrack', () => {
  it.each(STEPS.map((entry, index) => ({ ...entry, index })))(
    'on $step says what it allows, speaks "$word" and fills every stop up to it',
    ({ step, word, sentence, index }) => {
      const { knob, shown } = renderTrack(step);

      expect(shown()).toEqual({
        word,
        filled: STEPS.slice(0, index + 1).map((entry) => entry.step),
        sentences: [sentence],
      });
      expect(knob).toHaveAccessibleName('Claude Code');
      for (const [place, entry] of STEPS.entries()) {
        expect(screen.getByText(entry.word)).toHaveClass(
          place <= index ? 'text-(--color-ink)' : 'text-(--color-aside)',
        );
      }
    },
  );

  it.each([
    ['{ArrowRight}', 'change'],
    ['{ArrowLeft}', 'read'],
    ['{End}', 'delete'],
  ])('calls onMove once for %s, with %s, and stays where its step puts it', async (key, next) => {
    const user = userEvent.setup();
    const { onMove, knob, shown } = renderTrack('make');

    knob.focus();
    await user.keyboard(key);

    expect(onMove.mock.calls).toEqual([[next]]);
    expect(shown().word).toBe('Make');
  });

  it('calls onMove for no key at the end of the track', async () => {
    const user = userEvent.setup();
    const { onMove, knob } = renderTrack('delete');

    knob.focus();
    await user.keyboard('{ArrowRight}');

    expect(onMove).not.toHaveBeenCalled();
  });

  it('follows a drag with its fill, word and sentence, and calls onMove once, at the release', () => {
    const { onMove, knob, shown } = renderTrack('make');
    const pointer = pointerOn(knob);

    pointer.press(1);
    pointer.move(2);
    expect(shown()).toEqual({
      word: 'Change',
      filled: ['read', 'make', 'change'],
      sentences: ['Reads, makes and changes your decks and cards.'],
    });
    pointer.move(3);
    expect(shown().word).toBe('Delete');
    expect(onMove).not.toHaveBeenCalled();

    pointer.release(3);
    expect(onMove.mock.calls).toEqual([['delete']]);
  });

  it('calls onMove for no drag let go where it started, nor for one the browser takes over', () => {
    const { onMove, knob, shown } = renderTrack('make');
    const pointer = pointerOn(knob);

    pointer.press(1);
    pointer.move(3);
    pointer.move(1);
    pointer.release(1);

    pointer.press(1);
    pointer.move(3);
    pointer.takeOver();

    expect(onMove).not.toHaveBeenCalled();
    expect(shown().word).toBe('Make');
  });
});
