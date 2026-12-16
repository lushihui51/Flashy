import { useReducer } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { disconnectAssistant, moveAssistantStep, readAssistants } from 'src/api/assistant';
import type { components } from 'src/api/types';
import AssistantBlock from 'src/components/settings/AssistantBlock';
import { failureSentence } from 'src/lib/failureSentence';
import { usePageTitle } from 'src/lib/pageTitle';

type AssistantRead = components['schemas']['AssistantRead'];
type AssistantsRead = components['schemas']['AssistantsRead'];
type Step = components['schemas']['AssistantStep'];

const ASSISTANTS_KEY = ['assistants'];

/** One assistant's block with the writes on it, so that each assistant's failure and each press
 * being answered is its own. */
function ConnectedAssistant({ assistant }: { assistant: AssistantRead }) {
  const queryClient = useQueryClient();
  const readAgain = () => queryClient.invalidateQueries({ queryKey: ASSISTANTS_KEY });

  const disconnectMutation = useMutation({
    mutationFn: () => disconnectAssistant(assistant.id),
    // Awaited, so "Disconnect" stays held until the list comes back without the assistant.
    onSuccess: readAgain,
    // Not awaited, so the failure shows at once and not after the list.
    onError: () => void readAgain(),
  });

  const moveMutation = useMutation({
    mutationFn: (step: Step) => moveAssistantStep(assistant.id, step),
    // One assistant's moves are sent one after the other, so the last one made is the last one
    // the server writes.
    scope: { id: `assistant-step-${assistant.id}` },
    // The step the server took is written to the list, so the knob stays on it while the list is
    // read again and also when that read fails.
    onSuccess: (_, step) => {
      queryClient.setQueryData<AssistantsRead>(
        ASSISTANTS_KEY,
        (list) =>
          list && {
            ...list,
            assistants: list.assistants.map((row) =>
              row.id === assistant.id ? { ...row, step } : row,
            ),
          },
      );
    },
    onSettled: () => void readAgain(),
  });
  // TanStack Query tells a component of its mutation a tick after `mutate`, and in that tick the
  // knob would be drawn back on the step it left, so a move draws this component itself.
  const [, drawNow] = useReducer((draws: number) => draws + 1, 0);
  // Read from the cache at every draw, since the move's end can draw this component before the page
  // has handed it the list the step was written to, and the knob would stand on the old step in
  // between.
  const listedStep =
    queryClient
      .getQueryData<AssistantsRead>(ASSISTANTS_KEY)
      ?.assistants.find((row) => row.id === assistant.id)?.step ?? assistant.step;

  const lastWrite =
    moveMutation.submittedAt > disconnectMutation.submittedAt ? moveMutation : disconnectMutation;

  return (
    <AssistantBlock
      assistant={assistant}
      step={moveMutation.isPending ? moveMutation.variables : listedStep}
      onMoveStep={(step) => {
        moveMutation.mutate(step);
        drawNow();
      }}
      onDisconnect={() => disconnectMutation.mutate()}
      disconnecting={disconnectMutation.isPending}
      error={
        lastWrite.isError ? failureSentence(lastWrite.error, 'Assistant not found.') : undefined
      }
    />
  );
}

/** "Settings": everything a person sets up in Flashy, for a guest and a user alike. */
export default function SettingsPage() {
  usePageTitle('Settings');
  const assistantsQuery = useQuery({ queryKey: ASSISTANTS_KEY, queryFn: readAssistants });
  const assistants = assistantsQuery.data?.assistants ?? [];

  return (
    <div className="p-4 text-(--color-ink)">
      <h1 className="text-page leading-[2.125rem] font-bold tracking-[-0.02em]">Settings</h1>

      <section className="mt-5">
        <h2 className="text-action font-semibold">AI assistants</h2>
        <p className="mt-2 text-body leading-[1.3125rem] text-(--color-aside)">
          Let an AI assistant build decks with you.
        </p>

        {assistantsQuery.isPending && (
          <p className="mt-5 text-(--color-aside)">Loading assistants…</p>
        )}
        {assistantsQuery.isError && (
          <p role="alert" className="mt-5 text-sm text-(--color-wrong)">
            Could not load assistants.
          </p>
        )}
        {assistants.length > 0 && (
          <ul className="mt-5 flex flex-col gap-3.5">
            {assistants.map((assistant) => (
              <li key={assistant.id}>
                <ConnectedAssistant assistant={assistant} />
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
