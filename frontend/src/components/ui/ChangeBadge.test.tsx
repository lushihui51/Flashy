// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import ChangeBadge from 'src/components/ui/ChangeBadge';
import type { ChangeKind } from 'src/lib/changeKinds';

// Which way a chevron points: up when its middle point stands above its two ends. An SVG's y
// grows downward.
function pointing(path: Element): 'up' | 'down' {
  const [, startY, , middleY] = path.getAttribute('d')!.match(/-?\d+(\.\d+)?/g)!.map(Number);
  return middleY! < startY! ? 'up' : 'down';
}

function chevronCount(path: Element): number {
  return path.getAttribute('d')!.match(/M/g)!.length;
}

describe('ChangeBadge', () => {
  it.each<[ChangeKind, string, number]>([
    ['up_a_lot', 'var(--color-ink)', 2],
    ['up', 'var(--color-ink)', 1],
    ['down', 'var(--color-wrong)', 1],
    ['down_a_lot', 'var(--color-wrong)', 2],
  ])('draws %s as a surface ring, a %s disc and %i chevrons', (kind, fill, chevrons) => {
    const { container } = render(<ChangeBadge kind={kind} />);

    const [ring, disc] = container.querySelectorAll('circle');
    expect(ring).toHaveAttribute('fill', 'var(--color-surface)');
    expect(disc).toHaveAttribute('fill', fill);
    const path = container.querySelector('path')!;
    expect(chevronCount(path)).toBe(chevrons);
    expect(path).toHaveAttribute('fill', 'none');
    expect(path).toHaveAttribute('stroke', 'var(--color-surface)');
  });

  it('points up for the up kinds and down for the down kinds', () => {
    const { container } = render(
      <>
        <ChangeBadge kind="up" />
        <ChangeBadge kind="down" />
      </>,
    );

    const [up, down] = container.querySelectorAll('path');
    expect(pointing(up!)).toBe('up');
    expect(pointing(down!)).toBe('down');
  });

  it('draws no change as an aside-outlined circle and a dash', () => {
    const { container } = render(<ChangeBadge kind="no_change" />);

    const circles = container.querySelectorAll('circle');
    expect(circles).toHaveLength(1);
    expect(circles[0]).toHaveAttribute('fill', 'var(--color-surface)');
    expect(circles[0]).toHaveAttribute('stroke', 'var(--color-aside)');
    const dash = container.querySelector('path')!;
    expect(dash).toHaveAttribute('stroke', 'var(--color-aside)');
  });

  it('is silent, sized by a class in rem, and takes a class', () => {
    const { container } = render(<ChangeBadge kind="up" className="absolute" />);

    const svg = container.querySelector('svg')!;
    expect(svg).toHaveAttribute('aria-hidden', 'true');
    expect(svg).not.toHaveAttribute('width');
    expect(svg).not.toHaveAttribute('height');
    expect(svg).toHaveAttribute('class', expect.stringMatching(/\bsize-\[[\d.]+rem\]/));
    expect(svg).toHaveClass('absolute');
  });
});
