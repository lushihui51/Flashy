import { useState, type ReactNode } from 'react';
import * as Slider from '@radix-ui/react-slider';
import type { components } from 'src/api/types';

type Step = components['schemas']['AssistantStep'];

type StepTrackProps = {
  step: Step;
  /** The id of the element that names the assistant, which names the knob. */
  labelledBy: string;
  /** Called once, when the knob is let go on another step than `step`. */
  onMove: (step: Step) => void;
};

// In the order they stand on the track, each step including every one before it.
const STOPS: { step: Step; word: string; sentence: string }[] = [
  { step: 'read', word: 'Read', sentence: 'Reads your decks and cards.' },
  { step: 'make', word: 'Make', sentence: 'Reads your decks and cards, and makes new ones.' },
  { step: 'change', word: 'Change', sentence: 'Reads, makes and changes your decks and cards.' },
  {
    step: 'delete',
    word: 'Delete',
    sentence: 'Reads, makes, changes and deletes your decks and cards.',
  },
];
const LAST = STOPS.length - 1;

/** Where a stop's word stands: the first from the track's start, the last to its end, and each
 * other centred under its stop. */
function wordPlace(index: number): { className: string; left?: string } {
  if (index === 0) return { className: '-left-3.5' };
  if (index === LAST) return { className: '-right-3.5' };
  return { className: '-translate-x-1/2', left: `${(index / LAST) * 100}%` };
}

/** How far an assistant may go, as a knob on a track of four stops filled up to it, over the
 * sentence saying what its place allows. All of it follows the knob while it is dragged; the
 * caller's `step` places it at every other moment. */
export default function StepTrack({ step, labelledBy, onMove }: StepTrackProps): ReactNode {
  // The stop a held pointer has the knob on; null while no pointer holds it.
  const [dragged, setDragged] = useState<Step | null>(null);
  const shown = STOPS.findIndex((stop) => stop.step === (dragged ?? step));

  return (
    <div>
      <Slider.Root
        min={0}
        max={LAST}
        step={1}
        value={[shown]}
        onPointerDown={() => setDragged(step)}
        onValueChange={([index]) => {
          // A key's move comes through here too, after it was committed, and holds nothing.
          setDragged((held) => (held === null ? null : STOPS[index!]!.step));
        }}
        onValueCommit={([index]) => {
          const next = STOPS[index!]!.step;
          if (next !== step) onMove(next);
        }}
        // Follows every release, and also a drag the browser takes over for a scroll, which
        // commits nothing and so leaves the knob on `step`.
        onLostPointerCapture={() => setDragged(null)}
        // A swipe up or down that starts on the track still scrolls the page.
        className="relative flex h-7 touch-pan-y items-start select-none"
      >
        {/* Half a knob in from each side, so the knob's centre meets the first and last stop. */}
        <Slider.Track className="relative mx-3.5 h-1.5 grow self-center rounded-full bg-(--color-line)">
          <Slider.Range className="absolute h-full rounded-full bg-(--color-ink)" />
          {STOPS.map((stop, index) => (
            <span
              key={stop.step}
              data-stop={stop.step}
              data-filled={index <= shown || undefined}
              style={{ left: `${(index / LAST) * 100}%` }}
              className="absolute top-1/2 size-2.5 -translate-1/2 rounded-full border-2 border-(--color-line) bg-(--color-surface) data-filled:border-(--color-ink) data-filled:bg-(--color-ink)"
            />
          ))}
        </Slider.Track>
        <Slider.Thumb
          aria-labelledby={labelledBy}
          aria-valuetext={STOPS[shown]!.word}
          className="tappable block h-6.5 w-7 rounded-full bg-(--color-surface)"
        />
      </Slider.Root>

      <div className="relative mx-3.5 mt-2 h-5 text-label leading-5 font-semibold">
        {STOPS.map((stop, index) => {
          const { className, left } = wordPlace(index);
          return (
            <span
              key={stop.step}
              style={{ left }}
              className={`absolute ${className} ${index <= shown ? 'text-(--color-ink)' : 'text-(--color-aside)'}`}
            >
              {stop.word}
            </span>
          );
        })}
      </div>

      {/* Every sentence takes up its room, so one that wraps to fewer lines moves nothing that
          stands below. */}
      <p className="mt-2.5 grid text-sm text-(--color-aside)">
        {STOPS.map((stop, index) => (
          <span
            key={stop.step}
            aria-hidden={index !== shown || undefined}
            className={`col-start-1 row-start-1 ${index === shown ? '' : 'invisible'}`}
          >
            {stop.sentence}
          </span>
        ))}
      </p>
    </div>
  );
}
