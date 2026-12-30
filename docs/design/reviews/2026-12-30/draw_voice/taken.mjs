import { takenPitch, pitchAt } from "/home/user/sonore-sketch/app/draw_voice/model.js";
const t = Array.from({ length: 11 }, (_, i) => Math.round(i * 0.005 * 1e4) / 1e4);
const f0 = [120, 120, 120, 120, 120, 0, 120, 120, 120, 120, 120];
const line = takenPitch({ t, f0 });
console.log(JSON.stringify(line));
console.log("pitch at the measured-unvoiced window t=0.025:", pitchAt(line, 0.025));
const f0b = [120, 120, 120, 120, 0, 0, 120, 120, 120, 120, 120];
const line2 = takenPitch({ t, f0: f0b });
console.log(JSON.stringify(line2), [0.02, 0.025].map((x) => pitchAt(line2, x)));
