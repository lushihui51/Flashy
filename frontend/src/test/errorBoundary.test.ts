/// <reference types="node" />
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const SRC = fileURLToPath(new URL('..', import.meta.url));

// The route tree's own boundary, which App.test.tsx holds to one route.
const APP = join(SRC, 'App.tsx');

// Every component, page and module, leaving out the tests, since a test may build a boundary of its own.
function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name: string) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return sourceFiles(path);
    return /\.tsx?$/.test(name) && !/\.test\./.test(name) ? [path] : [];
  });
}

describe('the one error boundary', () => {
  it('lets no component outside the route tree catch a page that fails while it is drawn', () => {
    const boundaries = sourceFiles(SRC).filter(
      (path) =>
        path !== APP &&
        /\b(?:ErrorBoundary|errorElement|componentDidCatch|getDerivedStateFromError)\b/.test(
          readFileSync(path, 'utf8'),
        ),
    );

    expect(boundaries).toEqual([]);
  });
});
