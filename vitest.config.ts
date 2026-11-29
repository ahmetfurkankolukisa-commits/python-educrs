import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    // apps/run/test: the sandbox build publishes every file in apps/run/src, so its tests live beside it.
    include: ["packages/*/src/**/*.test.ts", "apps/*/src/**/*.test.ts", "apps/run/test/**/*.test.ts"],
  },
});
