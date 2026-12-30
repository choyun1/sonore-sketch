// Doc (Interface, Freehand): "simplified to the fewest breakpoints within a tolerance in Hz (Ramer–Douglas–Peucker)".
// Compare model.js's simplify with the true minimum (dynamic programming over kept subsets, same error measure).
import { simplify } from "/home/user/sonore-sketch/app/draw_speech/model.js";
function ok(s, i, j, tol) {
  const [t0, v0] = s[i], [t1, v1] = s[j];
  for (let k = i + 1; k < j; k++) { const [t, v] = s[k]; if (Math.abs(v - (v0 + (v1 - v0) * (t - t0) / (t1 - t0))) > tol) return false; }
  return true;
}
function fewest(s, tol) {
  const n = s.length, best = Array(n).fill(Infinity); best[0] = 1;
  for (let j = 1; j < n; j++) for (let i = 0; i < j; i++) if (best[i] + 1 < best[j] && ok(s, i, j, tol)) best[j] = best[i] + 1;
  return best[n - 1];
}
let seed = 1; const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
let worse = 0, trials = 2000, example = null;
for (let n = 0; n < trials; n++) {
  const s = Array.from({ length: 12 }, (_, i) => [i * 0.01, 1500 + 200 * (rand() - 0.5)]);
  const r = simplify(s, 15).length, m = fewest(s, 15);
  if (r > m) { worse++; if (!example || r - m > example.r - example.m) example = { s, r, m }; }
}
console.log(`random 12-point strokes, tolerance 15 Hz: RDP kept more than the minimum in ${worse} of ${trials}`);
console.log(`worst: RDP ${example.r} breakpoints, minimum ${example.m}`);
console.log(JSON.stringify(example.s.map(([t, v]) => [t, Math.round(v * 10) / 10])));
