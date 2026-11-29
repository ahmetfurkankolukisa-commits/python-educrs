# Contributing

Thanks for helping beginners learn Python! Every change is checked by CI, so you can contribute with confidence.

## Ground rules

1. **Plan first.** Architecture and algorithms are specified in `docs/00-MASTER-PLAN.md` before they are coded. One work package = one branch (git worktree) + one writer + one pull request; its map is `docs/plans/<id>.md` and is the pull request's first commit (`docs/plans/README.md` says what it contains). A package that changes a decision gets its line into the master plan before its code. The master plan, `docs/05-f3-mvp0.md`, this file, `CLAUDE.md` and `content/concepts.toml` are changed by the integrator only: if your package needs a change there, write it into your plan and the integrator lands it.
2. **Concept graph** (`content/concepts.toml`, changed by the integrator, see 1):
   - Concept ids are permanent — never rename or reuse one.
   - List only *direct, necessary* prerequisites; the validator rejects redundant ones.
   - Run `pnpm test:concepts`, then `pnpm docs:concepts` to regenerate `docs/01-concept-graph.md` (never edit that file by hand).
3. **Lessons** are step lists in `content/en/lessons/<concept>.toml` (start with an explain step, end with an exercise, at least 3 exercises). **Exercises** live in `content/en/exercises/<concept>/<slug>/` (`exercise.toml` + `.py` files). Run `pnpm content` after any change and commit the regenerated `content/build/` and `content/golden/` files; CI rejects stale ones. Every misconception needs a wrong program that triggers it (plan §3.2). Expected outputs and predict-output answers are computed, never typed.
4. **UI strings** go through `t("namespace.key")` from `@educrs/i18n` — no hard-coded text in components.
5. **Third-party UI libraries** are imported only inside `packages/ui`. `pnpm lint:deps` enforces this and the other boundaries.
6. **Colours** come from `packages/ui/src/tokens.css`; contrast is unit-tested in every theme.
7. **Dependencies** must pass the acceptance criteria in plan §2.4.1 (license, maintenance, a11y, size, types). Versions are pinned; Renovate proposes updates.
8. **Never weaken the sandbox** (`apps/run`): no `'unsafe-eval'`, no extra `connect-src`, no `postMessage` to `"*"`.

## Checks

CI runs everything on every pull request. Locally, run the tier your change needs (the highest one it touches):

| Tier | Change | Run locally |
|---|---|---|
| a | docs only | nothing |
| b | content only (`content/en/**`) | `python3 tools/content/pipeline.py --check --readability`, `pnpm content`, `pnpm test:content`, `pnpm test:concepts`, `pnpm test`; then read the generated wrong-tile/starter feedback (`docs/05-f3-mvp0.md` §16.7) |
| c | small UI or logic | `pnpm typecheck && pnpm test && pnpm lint:deps` (+ `pnpm build && pnpm budget`); new or changed e2e spec files on all four Playwright projects |
| d | risky: `apps/run`, CSP/`_headers`, `packages/store`, event schema, reward rules, grader/explainer, a new gate, first paint | targeted tests, then one full `pnpm run check` (run by the integrator) and break-to-prove: break the code on purpose and show the new test fails |

- A new test must have been seen red once against the unfixed code. Break-to-prove is required in tier d and for property tests.
- In prose, operators (`*`, `**`, `//`, `%`) always go in backticks: the lesson renderer reads `*…*` as emphasis.

```bash
pnpm run check   # everything CI runs: typecheck, unit + property tests, concept graph, CPython/Pyodide parity,
          # architecture rules (+ proof they fire), builds, JS budget, e2e on 4 browsers, Storybook scan
```

## Content license

By contributing to `content/` you agree to license your contribution under CC BY-SA 4.0; code contributions are MIT.
