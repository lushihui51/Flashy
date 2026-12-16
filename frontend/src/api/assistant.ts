import { client } from 'src/api/client';
import { unwrap, unwrapVoid } from 'src/api/unwrap';
import type { components } from 'src/api/types';

/** The user's connected assistants, most recently connected first, with the address an assistant
 * is given. */
export const readAssistants = async () => unwrap(await client.GET('/api/assistants'));

/** Sets how far the assistant may go, from its next call on. */
export const moveAssistantStep = async (
  assistantId: string,
  step: components['schemas']['AssistantStep'],
) =>
  unwrapVoid(
    await client.PATCH('/api/assistants/{assistant_id}', {
      params: { path: { assistant_id: assistantId } },
      body: { step },
    }),
  );

/** Ends the assistant's reach: its next call is refused. */
export const disconnectAssistant = async (assistantId: string) =>
  unwrapVoid(
    await client.DELETE('/api/assistants/{assistant_id}', {
      params: { path: { assistant_id: assistantId } },
    }),
  );
