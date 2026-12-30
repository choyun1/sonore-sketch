import { defaultPage } from "/home/user/sonore-sketch/app/document.js";
import fs from "node:fs";
const lv = JSON.parse(fs.readFileSync("/tmp/review_draw_spectrogram/levels.json"));
const page = defaultPage("draw_spectrogram"); page.draw_spectrogram.levels = lv.typical;
fs.writeFileSync("/tmp/review_draw_spectrogram/page_typical.json", JSON.stringify(page));
