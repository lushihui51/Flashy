// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { ComponentProps } from 'react';
import type { components } from 'src/api/types';
import AssistantBlock from 'src/components/settings/AssistantBlock';

const claude: components['schemas']['AssistantRead'] = {
  id: 'assistant_1',
  name: 'Claude Code',
  unnamed_number: null,
  step: 'make',
  connected_day: '2026-11-30',
};

const block = (props: Partial<ComponentProps<typeof AssistantBlock>> = {}) => (
  <AssistantBlock
    assistant={claude}
    step={claude.step}
    onMoveStep={() => {}}
    onDisconnect={() => {}}
    disconnecting={false}
    {...props}
  />
);

describe('AssistantBlock', () => {
  it('shows a named assistant, the day it connected as the server sends it, and Disconnect described by the name', () => {
    render(block());

    expect(screen.getByText('Claude Code')).toBeInTheDocument();
    expect(screen.getByText('Connected 2026-11-30')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Disconnect' })).toHaveAccessibleDescription(
      'Claude Code',
    );
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('shows an assistant that gave no name by its number', () => {
    render(block({ assistant: { ...claude, name: null, unnamed_number: 2 } }));

    expect(screen.getByText('Unnamed assistant 2')).toBeInTheDocument();
  });
});
