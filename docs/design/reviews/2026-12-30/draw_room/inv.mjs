import { startCurve, points, median } from "/home/user/sonore-sketch/app/draw_room/model.js";
for (const r of [0.3, 1, 3, 10]) {
  console.log(JSON.stringify({ r, inv: startCurve("inverted", r), real: startCurve("real", r) }));
}
