/// <reference types="node" />
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';
import { describe, expect, it } from 'vitest';

const SRC = fileURLToPath(new URL('..', import.meta.url));

// Ink as a background in each spelling Tailwind accepts, at an opacity: a number, a bracketed
// value or a variable after the slash. A letter, a digit or a hyphen before it makes a different
// class, so a variant's colon and an important's "!" still count.
const INK_AT_AN_OPACITY =
  /(?<![A-Za-z0-9-])bg-(?:ink|\(--color-ink\)|\[var\(--color-ink\)\])\/(?:[0-9.]+|\[[^\]\s]*\]|\([^)\s]*\))/g;

// Every .ts and .tsx file under src/, leaving out the tests and their helpers, since a test may
// hold the offence on purpose.
function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name: string) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory())
      return relative(SRC, path) === 'test' ? [] : sourceFiles(path);
    return /\.tsx?$/.test(name) && !/\.test\./.test(name) ? [path] : [];
  });
}

/** Every class that draws ink at an opacity as a background, found in a string or template
 * literal of `text`, as `<where>: <class>`. A comment is never read. */
export function inkBackgrounds(where: string, text: string): string[] {
  const source = ts.createSourceFile(where, text, ts.ScriptTarget.Latest, false, ts.ScriptKind.TSX);
  const found: string[] = [];
  const visit = (node: ts.Node) => {
    // A template's text arrives in pieces, one on each side of every `${}`.
    if (ts.isStringLiteralLike(node) || ts.isTemplateLiteralToken(node)) {
      for (const match of node.text.matchAll(INK_AT_AN_OPACITY)) {
        found.push(`${where}: ${match[0]}`);
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return found;
}

/** The declarations of the `dimming` utility in the stylesheet `css`, comments left out, or null
 * where it declares no such utility. */
export function dimmingDeclarations(css: string): string[] | null {
  const body = /@utility\s+dimming\s*\{([^}]*)\}/.exec(css.replace(/\/\*[\s\S]*?\*\//g, ''))?.[1];
  if (body === undefined) return null;
  return body
    .split(';')
    .map((declaration) => declaration.trim().replace(/\s+/g, ' '))
    .filter((declaration) => declaration !== '');
}

const INK_AT_35 = 'background-color: color-mix(in oklab, var(--color-ink) 35%, transparent)';

describe('one strength of dimming', () => {
  it('reports each spelling of ink at an opacity, variants and any value after the slash included', () => {
    expect(inkBackgrounds('a.tsx', 'const c = "fixed bg-(--color-ink)/50";')).toEqual([
      'a.tsx: bg-(--color-ink)/50',
    ]);
    expect(
      inkBackgrounds('a.tsx', 'const c = <i className="hover:bg-ink/35 !bg-ink/7.5" />;'),
    ).toEqual(['a.tsx: bg-ink/35', 'a.tsx: bg-ink/7.5']);
    expect(
      inkBackgrounds(
        'a.ts',
        'const c = `bg-[var(--color-ink)]/[0.2] ${x ? "md:bg-ink/(--a)" : ""}`;',
      ),
    ).toEqual(['a.ts: bg-[var(--color-ink)]/[0.2]', 'a.ts: bg-ink/(--a)']);
  });

  it('passes ink with no opacity, another colour, a comment and code', () => {
    expect(
      inkBackgrounds(
        'a.tsx',
        'const c = "bg-(--color-ink) bg-ink text-ink/50 bg-inky/50 dimming";',
      ),
    ).toEqual([]);
    expect(
      inkBackgrounds('a.tsx', 'const c = "bg-(--color-aside)/50 bg-[var(--color-line)]/20";'),
    ).toEqual([]);
    expect(
      inkBackgrounds(
        'a.tsx',
        '// bg-ink/50\n/* bg-(--color-ink)/50 */\nconst c = <i>{/* bg-ink/20 */}</i>;',
      ),
    ).toEqual([]);
    expect(inkBackgrounds('a.tsx', 'const c = <p>bg-ink/50</p>;')).toEqual([]);
  });

  it('finds none in any source file', () => {
    const files = sourceFiles(SRC);
    expect(files.length).toBeGreaterThan(40);
    const found = files.flatMap((file) =>
      inkBackgrounds(relative(SRC, file), readFileSync(file, 'utf8')),
    );
    expect(found).toEqual([]);
  });

  it('reads the dimming utility, and nothing else, from a stylesheet', () => {
    expect(
      dimmingDeclarations(
        '@utility tappable { border: 1px; }\n/* note */\n@utility dimming {\n  background-color: red; /* x */\n}',
      ),
    ).toEqual(['background-color: red']);
    expect(dimmingDeclarations('@utility dimming-x { background-color: red; }')).toBeNull();
    expect(dimmingDeclarations('@utility tappable { border: 1px; }')).toBeNull();
  });

  it('reads ink at 35% from dimming in index.css, as its one declaration', () => {
    const css = readFileSync(join(SRC, 'index.css'), 'utf8');
    expect(dimmingDeclarations(css)).toEqual([INK_AT_35]);
  });
});
