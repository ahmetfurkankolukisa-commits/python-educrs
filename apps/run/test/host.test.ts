// The sandbox host's two check deadlines (docs/plans/timeout-feedback.md). The REAL host.js runs
// against a fake window and fake workers, on fake timers.
//
// This file lives outside apps/run/src on purpose: the sandbox build publishes every file in src/.
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";

// The unbuilt source still holds the build-time token, so that is the app origin here.
const APP = "__APP_ORIGIN__";

class FakeWorker {
  static all: FakeWorker[] = [];
  onmessage: ((e: { data: unknown }) => void) | null = null;
  onerror: ((e: { message: string }) => void) | null = null;
  posted: Record<string, unknown>[] = [];
  terminated = false;
  constructor() { FakeWorker.all.push(this); }
  postMessage(m: Record<string, unknown>) { this.posted.push(m); }
  terminate() { this.terminated = true; }
  /** The worker's side: Python loaded, or a message from (possibly hostile) code inside it. */
  send(data: unknown) { this.onmessage?.({ data }); }
}

const toApp: Record<string, unknown>[] = [];
const parent = { postMessage: (m: Record<string, unknown>, origin: string) => { if (origin === APP) toApp.push(m); } };
let listener: (e: unknown) => unknown = () => {};
const fromApp = (data: Record<string, unknown>) => { void listener({ source: parent, origin: APP, data }); };
const flush = () => vi.advanceTimersByTimeAsync(0);
const resultFor = (runId: string) => toApp.find((m) => m.type === "result" && m.runId === runId);
const newest = () => FakeWorker.all[FakeWorker.all.length - 1] as FakeWorker;

beforeAll(async () => {
  vi.stubGlobal("Worker", FakeWorker);
  vi.stubGlobal("navigator", {}); // no service worker API: the host falls back to prefilled stdin
  vi.stubGlobal("window", {
    parent,
    top: {},
    addEventListener: (type: string, fn: (e: unknown) => unknown) => { if (type === "message") listener = fn; },
  });
  const loading = import("../src/host.js");
  await vi.waitFor(() => expect(FakeWorker.all).toHaveLength(1));
  FakeWorker.all[0]!.send({ type: "ready" }); // the active worker; the host awaits it at top level
  await loading;
  vi.useFakeTimers(); // from here on the host's deadlines run on the test's clock
  fromApp({ type: "hello", protocol: 1 });
  await flush();
  expect(toApp.map((m) => m.type)).toEqual(["hello-ack", "ready"]);
});

afterAll(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("sandbox host: a check that times out says which deadline passed", () => {
  it("a program still running after 10 s: reason 'time-limit', and the worker is killed", async () => {
    fromApp({ type: "check", runId: "c-loop", code: "while True:\n    pass", spec: "{}", seed: 1 });
    await flush();
    const w = newest(); // the warm spare: a fresh interpreter
    w.send({ type: "ready" });
    await flush();
    expect(w.posted).toMatchObject([{ type: "run", runId: "c-loop", mode: "check" }]);
    await vi.advanceTimersByTimeAsync(9_999);
    expect(resultFor("c-loop")).toBeUndefined();
    await vi.advanceTimersByTimeAsync(1);
    expect(resultFor("c-loop")).toMatchObject({ status: "timeout", reason: "time-limit" });
    expect(w.terminated).toBe(true);
  });

  it("a grading worker that never loads: reason 'not-started' after 45 s, never 'time-limit'", async () => {
    fromApp({ type: "check", runId: "c-stuck", code: 'print("hi")', spec: "{}", seed: 1 });
    await flush();
    const w = newest();
    await vi.advanceTimersByTimeAsync(44_999);
    expect(resultFor("c-stuck")).toBeUndefined();
    await vi.advanceTimersByTimeAsync(1);
    expect(resultFor("c-stuck")).toMatchObject({ status: "timeout", reason: "not-started" });
    expect(w.posted).toEqual([]); // the code never reached it
    expect(w.terminated).toBe(true);
  });

  it("code inside the worker cannot claim a reason: only the host's own clock sets it", async () => {
    fromApp({ type: "check", runId: "c-forged", code: "x", spec: "{}", seed: 1 });
    await flush();
    const w = newest();
    w.send({ type: "ready" });
    await flush();
    w.send({ type: "result", runId: "c-forged", status: "timeout", reason: "time-limit", extra: null });
    await flush();
    const r = resultFor("c-forged");
    expect(r).toMatchObject({ status: "timeout" });
    expect(r).not.toHaveProperty("reason");
    expect(w.terminated).toBe(true);
  });

  it("a check that finishes in time carries no reason", async () => {
    fromApp({ type: "check", runId: "c-ok", code: 'print("hello")', spec: "{}", seed: 1 });
    await flush();
    const w = newest();
    w.send({ type: "ready" });
    await flush();
    w.send({ type: "result", runId: "c-ok", status: "ok", extra: '{"passed":true}' });
    await flush();
    const r = resultFor("c-ok");
    expect(r).toMatchObject({ status: "ok", extra: '{"passed":true}' });
    expect(r).not.toHaveProperty("reason");
    // and its deadline is gone: nothing more arrives for it later
    await vi.advanceTimersByTimeAsync(60_000);
    expect(toApp.filter((m) => m.runId === "c-ok")).toHaveLength(1);
  });

  it("a grading worker that crashes mid-run ends the check at once as an error, never 'time-limit'", async () => {
    fromApp({ type: "check", runId: "c-crash", code: "x = 1", spec: "{}", seed: 1 });
    await flush();
    const w = newest();
    w.send({ type: "ready" });
    await flush();
    w.onerror?.({ message: "worker crashed" });
    await flush();
    const r = resultFor("c-crash");
    expect(r).toMatchObject({ status: "error", error: "grading worker crashed: worker crashed" });
    expect(r).not.toHaveProperty("reason");
    expect(w.terminated).toBe(true);
    // the 10 s deadline is gone: no later "time-limit" for the same check
    await vi.advanceTimersByTimeAsync(60_000);
    expect(toApp.filter((m) => m.runId === "c-crash")).toHaveLength(1);
  });

  it("a 'fatal' from a grading worker after it was ready ends the check at once as an error", async () => {
    fromApp({ type: "check", runId: "c-fatal", code: "x = 1", spec: "{}", seed: 1 });
    await flush();
    const w = newest();
    w.send({ type: "ready" });
    await flush();
    w.send({ type: "fatal", error: "Pyodide fatal error" });
    await flush();
    const r = resultFor("c-fatal");
    expect(r).toMatchObject({ status: "error", error: "grading worker crashed: Pyodide fatal error" });
    expect(r).not.toHaveProperty("reason");
    expect(w.terminated).toBe(true);
    await vi.advanceTimersByTimeAsync(60_000);
    expect(toApp.filter((m) => m.runId === "c-fatal")).toHaveLength(1);
    // and the next check still runs in a fresh worker
    fromApp({ type: "check", runId: "c-after", code: 'print("hi")', spec: "{}", seed: 1 });
    await flush();
    const w2 = newest();
    expect(w2).not.toBe(w);
    w2.send({ type: "ready" });
    await flush();
    w2.send({ type: "result", runId: "c-after", status: "ok", extra: '{"passed":true}' });
    await flush();
    expect(resultFor("c-after")).toMatchObject({ status: "ok" });
  });
});
