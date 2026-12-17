/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const INDEX_CSS = fileURLToPath(new URL('../index.css', import.meta.url));

/** The declarations of every rule of the stylesheet `css` whose selector is `body` alone, inside an
 * at-rule or not, as `<property>: <value>`, in order. A comment is never read. */
export function bodyDeclarations(css: string): string[] {
  const text = css.replace(/\/\*[\s\S]*?\*\//g, '');
  const found: string[] = [];
  let depth = 0;
  let prelude = '';
  // The body rule being read, and the depth of its braces.
  let body: { text: string; depth: number } | null = null;
  for (const character of text) {
    if (body !== null && !(character === '}' && depth === body.depth)) {
      body.text += character;
      if (character === '{') depth += 1;
      if (character === '}') depth -= 1;
    } else if (character === '{') {
      depth += 1;
      if (prelude.trim() === 'body') body = { text: '', depth };
      prelude = '';
    } else if (character === '}') {
      if (body !== null) {
        for (const declaration of body.text.split(';')) {
          const [property, ...value] = declaration.split(':');
          if (value.length > 0) found.push(`${property!.trim()}: ${value.join(':').trim()}`);
        }
        body = null;
      }
      depth -= 1;
      prelude = '';
    } else {
      // A statement or a declaration ends at its semicolon, before the next rule's selector.
      prelude = character === ';' ? '' : prelude + character;
    }
  }
  return found;
}

describe('a word wider than its line', () => {
  it('reads each rule for body alone, in an at-rule too, and never a comment', () => {
    expect(
      bodyDeclarations(
        "@import 'x';\nbody { margin: 0; overflow-wrap: anywhere }\nmain body { color: red; }",
      ),
    ).toEqual(['margin: 0', 'overflow-wrap: anywhere']);
    expect(bodyDeclarations('@layer base { body { overflow-wrap: break-word; } }')).toEqual([
      'overflow-wrap: break-word',
    ]);
    expect(bodyDeclarations('/* body { overflow-wrap: break-word; } */ main { }')).toEqual([]);
  });

  it('breaks inside itself by the rule on body in index.css', () => {
    expect(bodyDeclarations(readFileSync(INDEX_CSS, 'utf8'))).toContain(
      'overflow-wrap: break-word',
    );
  });
});
