// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import DeckLine from 'src/components/practice/DeckLine';

const DECKS = [
  { deck_id: 'd1', deck_name: 'Commands' },
  { deck_id: 'd2', deck_name: 'Ports' },
];

/** What a screen reader says for `node`, in document order: each image's label and each text. */
function spoken(node: Node): string {
  if (node instanceof Element && node.getAttribute('role') === 'img') {
    return node.getAttribute('aria-label') ?? '';
  }
  if (node.nodeType === Node.TEXT_NODE) return node.textContent ?? '';
  return Array.from(node.childNodes).map(spoken).join('');
}

describe('DeckLine', () => {
  it('says each deck as its mark, then its name, joined by " · "', () => {
    const { container } = render(<DeckLine decks={DECKS} />);

    expect(spoken(container)).toBe('Deck Commands · Deck Ports');
  });

  it('writes one deck with no joiner', () => {
    const { container } = render(<DeckLine decks={[{ deck_id: 'd2', deck_name: 'Ports' }]} />);

    expect(container).toHaveTextContent(/^Ports$/);
  });
});
