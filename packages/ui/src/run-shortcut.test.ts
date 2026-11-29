import { describe, expect, it } from "vitest";
import { bindsCommand, type Device } from "./run-shortcut.ts";

const SAFARI_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15";
const IPHONE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";
const CHROME_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const device = (d: Partial<Device>): Device => ({ platform: "", vendor: "", userAgent: "", maxTouchPoints: 0, ...d });

// The same answers CodeMirror gives (@codemirror/view `browser.mac`): the hint names the key it binds.
describe("bindsCommand", () => {
  it("is the Command key on a Mac, in any browser", () => {
    expect(bindsCommand(device({ platform: "MacIntel", vendor: "Apple Computer, Inc.", userAgent: SAFARI_UA }))).toBe(true);
    expect(bindsCommand(device({ platform: "MacIntel", vendor: "", userAgent: "Firefox" }))).toBe(true);
  });
  it("is the Command key on an iPhone and on an iPad that says it is a Mac", () => {
    expect(bindsCommand(device({ platform: "iPhone", vendor: "Apple Computer, Inc.", userAgent: IPHONE_UA, maxTouchPoints: 5 }))).toBe(true);
    expect(bindsCommand(device({ platform: "MacIntel", vendor: "Apple Computer, Inc.", userAgent: SAFARI_UA, maxTouchPoints: 5 }))).toBe(true);
  });
  it("is Ctrl on Windows, Linux and Android", () => {
    expect(bindsCommand(device({ platform: "Win32", vendor: "Google Inc.", userAgent: CHROME_UA }))).toBe(false);
    expect(bindsCommand(device({ platform: "Linux x86_64", vendor: "" }))).toBe(false);
    expect(bindsCommand(device({ platform: "Linux armv81", vendor: "Google Inc.", userAgent: "Mobile", maxTouchPoints: 5 }))).toBe(false);
  });
  it("is Ctrl in desktop Safari's engine on a non-Apple platform (the e2e runs WebKit on Linux)", () => {
    expect(bindsCommand(device({ platform: "Win32", vendor: "Apple Computer, Inc.", userAgent: SAFARI_UA }))).toBe(false);
  });
});
