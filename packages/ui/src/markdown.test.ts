import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { type Inline, parseInline, parseMarkdown } from "./markdown.ts";

/**
 * Emphasis the author did not mean. In prose an operator (`*`, `**`) must be in backticks
 * (docs/plans/README.md), because the parser reads `*…*` as emphasis. So outside code:
 * - no `*` may be left as literal text ("3 * 4 * 5"),
 * - an em/strong must hug its words ("2 ** 3 ** 2" makes a strong " 3 ") and
 * - must not sit inside a word or number ("3*4*5" makes an em "4").
 */
function strayEmphasis(md: string): string[] {
  const problems: string[] = [];
  const flat = (nodes: readonly Inline[]): string => nodes.map((n) => ("children" in n ? flat(n.children) : n.text)).join("");
  const walk = (nodes: readonly Inline[]) => {
    nodes.forEach((n, i) => {
      if (n.kind === "text" && n.text.includes("*")) problems.push(`literal * in prose: "${n.text}"`);
      if (n.kind !== "em" && n.kind !== "strong") return;
      const inner = flat(n.children);
      if (inner !== inner.trim()) problems.push(`${n.kind} with spaces at its edge: "${inner}"`);
      const before = nodes[i - 1], after = nodes[i + 1];
      if (before?.kind === "text" && /[\p{L}\p{N}]$/u.test(before.text)) problems.push(`${n.kind} inside a word: "${before.text}|${inner}"`);
      if (after?.kind === "text" && /^[\p{L}\p{N}]/u.test(after.text)) problems.push(`${n.kind} inside a word: "${inner}|${after.text}"`);
      walk(n.children);
    });
  };
  for (const b of parseMarkdown(md)) if (b.kind === "p") walk(b.children);
  return problems;
}

describe("markdown subset", () => {
  it("inline code, strong and emphasis, nested", () => {
    expect(parseInline("Use `print`, *not* **`Print` or PRINT**")).toEqual([
      { kind: "text", text: "Use " },
      { kind: "code", text: "print" },
      { kind: "text", text: ", " },
      { kind: "em", children: [{ kind: "text", text: "not" }] },
      { kind: "text", text: " " },
      { kind: "strong", children: [{ kind: "code", text: "Print" }, { kind: "text", text: " or PRINT" }] },
    ]);
  });

  it("unmatched markers and HTML stay literal text (no markup injection)", () => {
    expect(parseInline("a * b ` c <script>alert(1)</script> **x")).toEqual([{ kind: "text", text: "a * b ` c <script>alert(1)</script> **x" }]);
  });

  it("paragraphs, fenced and indented code blocks", () => {
    const md = "Type this:\n\n```python\nprint(\"hi\")\n```\nIt prints:\n\n    hi\n    there\n\nDone **now**.";
    expect(parseMarkdown(md)).toEqual([
      { kind: "p", children: [{ kind: "text", text: "Type this:" }] },
      { kind: "code", lang: "python", text: 'print("hi")' },
      { kind: "p", children: [{ kind: "text", text: "It prints:" }] },
      { kind: "code", lang: null, text: "hi\nthere" },
      { kind: "p", children: [{ kind: "text", text: "Done " }, { kind: "strong", children: [{ kind: "text", text: "now" }] }, { kind: "text", text: "." }] },
    ]);
  });

  it("joins wrapped lines of one paragraph", () => {
    expect(parseMarkdown("one\ntwo\n\nthree")).toEqual([
      { kind: "p", children: [{ kind: "text", text: "one two" }] },
      { kind: "p", children: [{ kind: "text", text: "three" }] },
    ]);
  });

  it("every prompt, explanation and message in the real content parses without losing text", () => {
    const bundle = JSON.parse(readFileSync(new URL("../../../content/build/exercises.json", import.meta.url), "utf8"));
    const texts: string[] = [];
    for (const e of bundle.exercises) {
      texts.push(e.prompt, ...e.hints);
      if (e.predict) texts.push(e.predict.explanation, ...Object.values(e.predict.option_misconceptions).map((m: any) => m.message));
      if (e.fill) texts.push(e.fill.explanation, ...Object.values(e.fill.tile_misconceptions).map((m: any) => m.message));
      for (const m of e.misconceptions ?? []) texts.push(m.message);
    }
    for (const l of bundle.lessons) for (const s of l.steps) if (s.text) texts.push(s.text);
    const flat = (nodes: any[]): string => nodes.map((n) => (n.children ? flat(n.children) : n.text)).join("");
    for (const t of texts) {
      const blocks = parseMarkdown(t);
      const words = (s: string) => s.replace(/[`*\s]/g, "");
      const rendered = blocks.map((b) => (b.kind === "p" ? flat(b.children as any[]) : b.text)).join("");
      expect(words(rendered), t).toBe(words(t.replace(/```\w*/g, "")));
      expect(strayEmphasis(t), t).toEqual([]);
    }
  });

  it("the stray-emphasis check catches operators written without backticks", () => {
    expect(strayEmphasis("Press **Run**, *then* `3 * 4`.\n\n    ****\n    * box")).toEqual([]);
    expect(strayEmphasis("It shows 3 * 4 * 5.")).not.toEqual([]); // literal *
    expect(strayEmphasis("It shows 3*4*5.")).not.toEqual([]); // em "4" inside a number
    expect(strayEmphasis("Try 2 ** 3 ** 2.")).not.toEqual([]); // strong " 3 "
  });
});
