// @vitest-environment jsdom
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import KeyButton from 'src/components/ui/KeyButton';

describe('KeyButton', () => {
  it('is a plain button spoken "Key"', () => {
    render(<KeyButton open={false} onClick={() => {}} />);

    expect(screen.getByRole('button', { name: 'Key' })).toHaveAttribute('type', 'button');
  });

  it('calls onClick when pressed', async () => {
    const onClick = vi.fn();
    render(<KeyButton open={false} onClick={onClick} />);

    await userEvent.click(screen.getByRole('button', { name: 'Key' }));

    expect(onClick).toHaveBeenCalledOnce();
  });

  it('closed, has a surface face and an ink "i"', () => {
    const { container } = render(<KeyButton open={false} onClick={() => {}} />);

    expect(screen.getByRole('button', { name: 'Key' })).toHaveAttribute('aria-expanded', 'false');
    const [shadow, face, dot] = container.querySelectorAll('circle');
    expect(shadow).toHaveAttribute('fill', 'var(--color-ink)');
    expect(face).toHaveAttribute('fill', 'var(--color-surface)');
    expect(face).toHaveAttribute('stroke', 'var(--color-ink)');
    expect(dot).toHaveAttribute('fill', 'var(--color-ink)');
    expect(container.querySelector('path')).toHaveAttribute('stroke', 'var(--color-ink)');
  });

  it('open, has an ink face and a surface "i"', () => {
    const { container } = render(<KeyButton open onClick={() => {}} />);

    expect(screen.getByRole('button', { name: 'Key' })).toHaveAttribute('aria-expanded', 'true');
    const [shadow, face, dot] = container.querySelectorAll('circle');
    expect(shadow).toHaveAttribute('fill', 'var(--color-ink)');
    expect(face).toHaveAttribute('fill', 'var(--color-ink)');
    expect(dot).toHaveAttribute('fill', 'var(--color-surface)');
    expect(container.querySelector('path')).toHaveAttribute('stroke', 'var(--color-surface)');
  });

  it('is sized by classes in rem', () => {
    const { container } = render(<KeyButton open={false} onClick={() => {}} />);

    const svg = container.querySelector('svg')!;
    expect(svg).not.toHaveAttribute('width');
    expect(svg).not.toHaveAttribute('height');
    expect(svg).toHaveAttribute('class', expect.stringMatching(/\bh-\[[\d.]+rem\]/));
    expect(svg).toHaveAttribute('class', expect.stringMatching(/\bw-\[[\d.]+rem\]/));
  });
});
