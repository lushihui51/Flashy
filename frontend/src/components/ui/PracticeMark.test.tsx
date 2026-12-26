// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import PracticeMark from 'src/components/ui/PracticeMark';

describe('PracticeMark', () => {
  it('is an image named "Practice"', () => {
    render(<PracticeMark />);

    expect(screen.getByRole('img', { name: 'Practice' })).toBeInTheDocument();
  });

  it('draws an outline in the color of its words', () => {
    const { container } = render(<PracticeMark />);

    const svg = container.querySelector('svg')!;
    expect(svg).toHaveAttribute('fill', 'none');
    expect(svg).toHaveAttribute('stroke', 'currentColor');
  });
});
