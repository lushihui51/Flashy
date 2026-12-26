// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithRouter } from 'src/test/testUtils';
import Logo from 'src/components/shell/Logo';

describe('Logo', () => {
  it('renders a link to /', () => {
    renderWithRouter(<Logo />);
    expect(screen.getByRole('link', { name: /flashy home/i })).toHaveAttribute('href', '/');
  });

  it('draws the word as a yellow F followed by the text lashy', () => {
    renderWithRouter(<Logo />);
    const link = screen.getByRole('link', { name: /flashy home/i });

    expect(link).toHaveTextContent(/^lashy$/);
    const drawing = link.firstElementChild!;
    expect(drawing.tagName.toLowerCase()).toBe('svg');
    expect(drawing.querySelector('[fill="var(--color-main-action)"]')).not.toBeNull();
  });
});
