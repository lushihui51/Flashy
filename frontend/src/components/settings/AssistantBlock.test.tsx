// @vitest-environment jsdom
import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { components } from 'src/api/types';
import AssistantBlock from 'src/components/settings/AssistantBlock';

const claude: components['schemas']['AssistantRead'] = {
  id: 'assistant_1',
  name: 'Claude Code',
  unnamed_number: null,
  step: 'make',
  connected_day: '2026-11-30',
};

describe('AssistantBlock', () => {
  it('shows a named assistant, the day it connected as the server sends it, and Disconnect described by the name', () => {
    render(<AssistantBlock assistant={claude} onDisconnect={() => {}} disconnecting={false} />);

    expect(screen.getByText('Claude Code')).toBeInTheDocument();
    expect(screen.getByText('Connected 2026-11-30')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Disconnect' })).toHaveAccessibleDescription(
      'Claude Code',
    );
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('shows an assistant that gave no name by its number', () => {
    render(
      <AssistantBlock
        assistant={{ ...claude, name: null, unnamed_number: 2 }}
        onDisconnect={() => {}}
        disconnecting={false}
      />,
    );

    expect(screen.getByText('Unnamed assistant 2')).toBeInTheDocument();
  });

  it('acts at the first press, and not at all while a press is being answered', async () => {
    const user = userEvent.setup();
    const onDisconnect = vi.fn();
    const { rerender } = render(
      <AssistantBlock assistant={claude} onDisconnect={onDisconnect} disconnecting={false} />,
    );
    await user.click(screen.getByRole('button', { name: 'Disconnect' }));
    expect(onDisconnect).toHaveBeenCalledTimes(1);

    rerender(<AssistantBlock assistant={claude} onDisconnect={onDisconnect} disconnecting />);
    await user.click(screen.getByRole('button', { name: 'Disconnect' }));
    expect(onDisconnect).toHaveBeenCalledTimes(1);
  });

  it('shows the sentence for what failed', () => {
    render(
      <AssistantBlock
        assistant={claude}
        onDisconnect={() => {}}
        disconnecting={false}
        error="Assistant not found."
      />,
    );

    expect(screen.getByRole('alert')).toHaveTextContent('Assistant not found.');
  });
});
