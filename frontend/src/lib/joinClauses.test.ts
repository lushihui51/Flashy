import { describe, it, expect } from 'vitest';
import { joinClauses } from 'src/lib/joinClauses';

describe('joinClauses', () => {
  it('is empty for zero clauses', () => {
    expect(joinClauses([])).toBe('');
  });
});
