import { defaultPage, forLink } from "/home/user/sonore-sketch/app/document.js";
import { encodeState } from "/home/user/sonore-sketch/app/share.js";
globalThis.btoa ??= (s) => Buffer.from(s, "binary").toString("base64");
for (const tab of ["draw_speech", "draw_modulation"]) {
  const page = { ...defaultPage(tab), sonore: "0.11.0" };
  const json = JSON.stringify(forLink(page));
  const link = encodeState(forLink(page));
  console.log(tab, "json bytes", json.length, "link chars", link.length);
  for (const [k, v] of Object.entries(page)) { const n = JSON.stringify(v)?.length ?? 0; if (n > 200) console.log("   ", k, n); }
}
