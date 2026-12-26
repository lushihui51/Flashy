// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import PromptMark from 'src/components/ui/PromptMark';

describe('PromptMark', () => {
  it('draws shown as a solid ink dot', () => {
    const { container } = render(<PromptMark shown />);

    const circles = container.querySelectorAll('circle');
    expect(circles).toHaveLength(1);
    expect(circles[0]).toHaveAttribute('fill', 'var(--color-ink)');
  });

  it('draws not shown as an empty line-coloured ring', () => {
    const { container } = render(<PromptMark shown={false} />);

    const circles = container.querySelectorAll('circle');
    expect(circles).toHaveLength(1);
    expect(circles[0]).toHaveAttribute('fill', 'none');
    expect(circles[0]).toHaveAttribute('stroke', 'var(--color-line)');
  });

  it('is silent, and sized by a class in rem', () => {
    const { container } = render(<PromptMark shown />);

    const svg = container.querySelector('svg')!;
    expect(svg).toHaveAttribute('aria-hidden', 'true');
    expect(svg).not.toHaveAttribute('width');
    expect(svg).not.toHaveAttribute('height');
    expect(svg).toHaveAttribute('class', expect.stringMatching(/\bsize-\[[\d.]+rem\]/));
  });
});
