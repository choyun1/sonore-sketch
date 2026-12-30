import { defaultPage } from "/home/user/sonore-sketch/app/document.js";
import { encodeState } from "/home/user/sonore-sketch/app/share.js";
import fs from "node:fs";
const lv = JSON.parse(fs.readFileSync("/tmp/review_draw_spectrogram/levels.json"));
for (const [name, levels] of Object.entries(lv)) {
  const page = defaultPage("draw_spectrogram"); page.draw_spectrogram.levels = levels;
  console.log(name, "levels", levels.length, "whole link #state= chars", encodeState(page).length);
}
const p = defaultPage("draw_spectrogram"); p.draw_spectrogram.levels = "";
console.log("rest of page alone", encodeState(p).length);
