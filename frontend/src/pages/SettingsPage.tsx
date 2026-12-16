import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { disconnectAssistant, readAssistants } from 'src/api/assistant';
import type { components } from 'src/api/types';
import AssistantBlock from 'src/components/settings/AssistantBlock';
import { failureSentence } from 'src/lib/failureSentence';
import { usePageTitle } from 'src/lib/pageTitle';

const ASSISTANTS_KEY = ['assistants'];

/** One assistant's block with the writes on it, so that each assistant's failure and each press
 * being answered is its own. */
function ConnectedAssistant({ assistant }: { assistant: components['schemas']['AssistantRead'] }) {
  const queryClient = useQueryClient();
  const readAgain = () => queryClient.invalidateQueries({ queryKey: ASSISTANTS_KEY });

  const disconnectMutation = useMutation({
    mutationFn: () => disconnectAssistant(assistant.id),
    // Awaited, so "Disconnect" stays held until the list comes back without the assistant.
    onSuccess: readAgain,
    // Not awaited, so the failure shows at once and not after the list.
    onError: () => void readAgain(),
  });

  return (
    <AssistantBlock
      assistant={assistant}
      onDisconnect={() => disconnectMutation.mutate()}
      disconnecting={disconnectMutation.isPending}
      error={
        disconnectMutation.isError
          ? failureSentence(disconnectMutation.error, 'Assistant not found.')
          : undefined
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
