import { useId, type ReactNode } from 'react';
import type { components } from 'src/api/types';
import StepTrack from 'src/components/settings/StepTrack';

type Step = components['schemas']['AssistantStep'];

type AssistantBlockProps = {
  assistant: components['schemas']['AssistantRead'];
  /** The step the knob stands on: the one being sent while a move is being answered, and the assistant's own otherwise. */
  step: Step;
  /** Called once, when the knob is let go on another step than `step`. */
  onMoveStep: (step: Step) => void;
  onDisconnect: () => void;
  /** Whether a press on "Disconnect" is being answered; a second press then does nothing. */
  disconnecting: boolean;
  /** The sentence for what failed last on this assistant, shown in its block. */
  error?: string;
};

/** A connected assistant on Settings: its name over the day it connected, beside "Disconnect", over
 * the knob that sets how far it may go. */
export default function AssistantBlock({
  assistant,
  step,
  onMoveStep,
  onDisconnect,
  disconnecting,
  error,
}: AssistantBlockProps): ReactNode {
  const nameId = useId();

  return (
    <div className="rounded-[1.125rem] border border-(--color-line) bg-(--color-surface) p-4 text-(--color-ink)">
      {/* The name keeps at least the width of the line beneath it, so "Disconnect" drops below
          both where the two no longer fit side by side. */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="min-w-0 grow basis-36">
          <span
            id={nameId}
            className="line-clamp-2 text-action leading-6 font-semibold break-words"
          >
            {assistant.name ?? `Unnamed assistant ${assistant.unnamed_number}`}
          </span>
          <span className="block text-label leading-4.5 text-(--color-aside)">
            Connected {assistant.connected_day}
          </span>
        </div>
        <button
          type="button"
          aria-describedby={nameId}
          disabled={disconnecting}
          onClick={onDisconnect}
          className="tappable-sm h-9 shrink-0 rounded-full bg-(--color-surface) px-3.5 text-sm font-semibold"
        >
          Disconnect
        </button>
      </div>
      <div className="mt-4.5">
        <StepTrack step={step} labelledBy={nameId} onMove={onMoveStep} />
      </div>
      {error && (
        <p role="alert" className="mt-2 text-sm text-(--color-wrong)">
          {error}
        </p>
      )}
    </div>
  );
}
