/**
 * Which key the Run shortcut uses on this device, decided exactly as CodeMirror decides what "Mod"
 * means (`mac: ios || /Mac/.test(navigator.platform)` in @codemirror/view): the line under the
 * editor must name the key that really runs the code. It is decided before CodeMirror has loaded,
 * so it cannot ask CodeMirror; e2e/helpers.ts `modKey` mirrors the same rule for the tests.
 */
export interface Device {
  platform: string;
  vendor: string;
  userAgent: string;
  maxTouchPoints: number;
}

/** True when "Mod" is the Command key (Apple devices, iPads that say they are Macs included). */
export function bindsCommand(d: Device): boolean {
  const ios = /Apple Computer/.test(d.vendor) && (/Mobile\/\w+/.test(d.userAgent) || d.maxTouchPoints > 2);
  return ios || /Mac/.test(d.platform);
}
