// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import DeckMark from 'src/components/ui/DeckMark';

describe('DeckMark', () => {
  it('is an image named "Deck"', () => {
    render(<DeckMark />);

    expect(screen.getByRole('img', { name: 'Deck' })).toBeInTheDocument();
  });

  it('draws an outline in the color of its words', () => {
    const { container } = render(<DeckMark />);

    const svg = container.querySelector('svg')!;
    expect(svg).toHaveAttribute('fill', 'none');
    expect(svg).toHaveAttribute('stroke', 'currentColor');
  });
});
