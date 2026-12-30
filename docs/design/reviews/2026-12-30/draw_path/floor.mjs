import { defaultSection, withSpeed, speedPoints, timeline, pathLength } from "/home/user/sonore-sketch/app/draw_path/model.js";
const duration = 2;
const s = withSpeed(defaultSection(), [[0, 1/8], [0.45, 1/8], [0.55, 8], [1, 8]]);
console.log("stored speed", JSON.stringify(s.speed));
const L = pathLength(s), avg = L / duration;
const path = timeline(s, duration);
const shown = speedPoints(s);
// actual speed on the first quarter and last quarter of the path
const speedBetween = (f0, f1) => {
  const i0 = path.along.findIndex((a) => a >= f0), i1 = path.along.findIndex((a) => a >= f1);
  return ((path.along[i1] - path.along[i0]) * L) / (path.times[i1] - path.times[i0]);
};
console.log(`path ${L.toFixed(2)} m, duration ${duration} s, average ${avg.toFixed(2)} m/s`);
console.log(`first half: track shows ${(shown[0][1] * avg).toFixed(2)} m/s, sound moves at ${speedBetween(0.1, 0.4).toFixed(2)} m/s`);
console.log(`second half: track shows ${(shown[shown.length - 1][1] * avg).toFixed(2)} m/s, sound moves at ${speedBetween(0.6, 0.9).toFixed(2)} m/s`);
console.log(`time to the halfway point: ${path.times[path.along.findIndex((a) => a >= 0.5)].toFixed(3)} s`);
