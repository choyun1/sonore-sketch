import { defaultPage } from "/home/user/sonore-sketch/app/document.js";
import { encodeState } from "/home/user/sonore-sketch/app/share.js";
import { EXAMPLE_LEVELS } from "/home/user/sonore-sketch/app/draw_spectrogram/model.js";
const page = defaultPage("draw_spectrogram");
const total = encodeState(page).length;
console.log("whole default page link chars", total);
console.log("sections", Object.keys(page));
for (const [k,v] of Object.entries(page)) console.log(k, JSON.stringify(v).length);
console.log("EXAMPLE_LEVELS length", EXAMPLE_LEVELS.length);
