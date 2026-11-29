import { describe, expect, it, vi } from "vitest";
import { SandboxClient } from "./sandbox.ts";

describe("SandboxClient security", () => {
  it("generates unpredictable UUID-based runIds for run and check", () => {
    const posted: Record<string, unknown>[] = [];
    const fakeFrame = {
      contentWindow: {
        postMessage: (msg: Record<string, unknown>) => posted.push(msg),
      },
    } as unknown as HTMLIFrameElement;

    const origWin = globalThis.window;
    (globalThis as Record<string, unknown>).window = {
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
    };
    try {
      const client = new SandboxClient("https://sandbox.invalid");
      const cleanup = client.attach(fakeFrame, vi.fn());
      const runId = client.run("print(1)", {
        stdout: vi.fn(),
        stderr: vi.fn(),
        stdin: vi.fn(),
        result: vi.fn(),
      });
      void client.check("print(1)", { check: { kind: "stdout" } }, 1);
      const checkMsg = posted.find((m) => m.type === "check");

      expect(runId).toMatch(/^r-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i);
      expect(checkMsg?.runId).toMatch(/^c-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i);
      expect(checkMsg?.runId).not.toBe(runId);
      cleanup();
    } finally {
      (globalThis as Record<string, unknown>).window = origWin;
    }
  });
});

describe("SandboxClient.check: the host's reply (docs/plans/timeout-feedback.md)", () => {
  const ORIGIN = "https://sandbox.invalid";

  async function reply(answer: (runId: string) => Record<string, unknown>) {
    const posted: Record<string, unknown>[] = [];
    const contentWindow = { postMessage: (msg: Record<string, unknown>) => posted.push(msg) };
    const fakeFrame = { contentWindow } as unknown as HTMLIFrameElement;
    let onMessage: ((e: unknown) => void) | null = null;
    const origWin = globalThis.window;
    (globalThis as Record<string, unknown>).window = {
      addEventListener: (_type: string, fn: (e: unknown) => void) => { onMessage = fn; },
      removeEventListener: vi.fn(),
    };
    try {
      const client = new SandboxClient(ORIGIN);
      const cleanup = client.attach(fakeFrame, vi.fn());
      const pending = client.check("while True:\n    pass", { check: { kind: "stdout" } }, 1);
      const runId = posted.find((m) => m.type === "check")?.runId as string;
      onMessage!({ origin: ORIGIN, source: contentWindow, data: { type: "result", runId, ...answer(runId) } });
      const r = await pending;
      cleanup();
      return r;
    } finally {
      (globalThis as Record<string, unknown>).window = origWin;
    }
  }

  it("passes on the status and which deadline passed", async () => {
    expect(await reply(() => ({ status: "timeout", reason: "time-limit", error: "no result after 10000 ms" })))
      .toEqual({ status: "timeout", reason: "time-limit", extra: null });
    expect(await reply(() => ({ status: "timeout", reason: "not-started" })))
      .toEqual({ status: "timeout", reason: "not-started", extra: null });
  });

  it("an older sandbox sends no reason; a reason that is not a string is dropped", async () => {
    expect(await reply(() => ({ status: "timeout" }))).toEqual({ status: "timeout", reason: null, extra: null });
    expect(await reply(() => ({ status: "timeout", reason: { evil: true } }))).toEqual({ status: "timeout", reason: null, extra: null });
  });

  it("a grade still comes through as the raw payload", async () => {
    expect(await reply(() => ({ status: "ok", extra: '{"passed":true}' }))).toEqual({ status: "ok", reason: null, extra: '{"passed":true}' });
  });
});
