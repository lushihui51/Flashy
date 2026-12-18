// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import RunMark from 'src/components/ui/RunMark';

describe('RunMark', () => {
  it('is an image named "Run"', () => {
    render(<RunMark />);

    expect(screen.getByRole('img', { name: 'Run' })).toBeInTheDocument();
  });

  it('draws an outline in the color of its words', () => {
    const { container } = render(<RunMark />);

    const svg = container.querySelector('svg')!;
    expect(svg).toHaveAttribute('fill', 'none');
    expect(svg).toHaveAttribute('stroke', 'currentColor');
  });
});
