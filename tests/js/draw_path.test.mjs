import assert from "node:assert/strict";
import { test } from "node:test";

import { clearTab, defaultPage, openDocument, stretchPage, tabState } from "../../app/document.js";
import {
  MIN_DISTANCE, SPEED_RANGE, check, defaultSection, elevationAt, elevationPoints, pathLength, pointAlong, positionAt, speedPoints, timeline, upgradeSection, withElevation, withSpeed,
} from "../../app/draw_path/model.js";

test("the starting page has a path, and its state passes the check", () => {
  const state = tabState(defaultPage(), "draw_path");
  assert.equal(state.draw_path, 1);
  assert.ok(state.stroke.length > 2);
  assert.equal(check(state), state);
});

test("a document saved before the tab existed opens with the starting path", () => {
  const { draw_path: _paths, ...older } = defaultPage();
  assert.deepEqual(openDocument(older).draw_path, defaultSection());
});

test("the dot follows the stroke at its own pace, stretched to the duration", () => {
  // drawn slowly for the first meter (0.8 s) and fast for the next three (0.2 s)
  const section = { ...defaultSection(), stroke: [[0, -2, 1], [0.8, -1, 1], [1, 2, 1]] };
  const path = timeline(section, 2);
  // the 30 ms smoothing rounds the ends off a little, as in sonore_sketch.draw_path
  assert.ok(Math.abs(positionAt(path, 0).point[0] + 2) < 0.05);
  assert.ok(Math.abs(positionAt(path, 0.8).point[0] + 1.5) < 0.02); // stroke time 0.4, in the slow part
  assert.ok(Math.abs(positionAt(path, 2).point[0] - 2) < 0.2);
  const still = timeline({ ...section, stroke: [[0, 1, 1]] }, 2);
  assert.deepEqual(positionAt(still, 1).point, [1, 1]); // one point: a still source
});

test("an even speed track moves at one pace, and the marker's point does not depend on the speed", () => {
  const section = withSpeed({ ...defaultSection(), stroke: [[0, -2, 1], [0.8, -1, 1], [1, 2, 1]] }, [[0, 1], [1, 1]]);
  const path = timeline(section, 2);
  const length = pathLength(section);
  assert.ok(length > 3.7 && length < 4);
  for (const t of [0.5, 1, 1.5]) assert.ok(Math.abs(positionAt(path, t).along - t / 2) < 0.005);
  const drawn = timeline({ ...section, speed: null }, 2);
  assert.deepEqual(pointAlong(path, 0.3), pointAlong(drawn, 0.3));
});

test("the speed track is kept relative to the average, and starts as drawn", () => {
  const section = { ...defaultSection(), stroke: [[0, -2, 1], [0.8, -1, 1], [1, 2, 1]] };
  // drawn: a quarter of the path slowly, the rest fast
  const drawn = speedPoints(section);
  const at = (fraction) => drawn.reduce((best, point) => (Math.abs(point[0] - fraction) < Math.abs(best[0] - fraction) ? point : best))[1];
  assert.ok(at(0.1) < 1 && at(0.7) > 2);
  // a track twice as fast in its second half: rescaled so the trip's time stays the duration's
  const shaped = withSpeed(section, [[0, 1], [0.49, 1], [0.51, 2], [1, 2]]).speed;
  assert.deepEqual(shaped[0], [0, 0.49, 0.51, 1]);
  assert.ok(Math.abs(shaped[1][3] / shaped[1][0] - 2) < 1e-3); // the shape stays
  assert.ok(Math.abs(shaped[1][0] - 0.75) < 0.01); // about 1/2 (1/0.75 + 1/1.5) = 1
});

test("elevation is a number while flat, breakpoints along the path otherwise, within the measured range", () => {
  const section = defaultSection();
  assert.equal(withElevation(section, [[0, 10], [1, 10]]).elevation_along, 10);
  const lifted = withElevation(section, [[0, 0], [0.5, 120], [1.2, -70]]);
  assert.deepEqual(lifted.elevation_along, [[0, 0.5, 1], [0, 90, -40]]);
  assert.equal(elevationAt(lifted, 0.25), 45);
  assert.deepEqual(elevationPoints(section), [[0, 0], [1, 0]]);
});

test("the elevation track stays where it is along the path when the duration changes", () => {
  const page = { ...defaultPage(), duration: 1, draw_path: withElevation(defaultSection(), [[0, 0], [1, 60]]) };
  const stretched = stretchPage(page, 3);
  assert.deepEqual(stretched.draw_path.elevation_along, [[0, 1], [0, 60]]);
  assert.deepEqual(stretched.draw_path.stroke, page.draw_path.stroke);
});

test("a section saved with the elevation over time opens with it along the path", () => {
  // a straight even pass drawn over 2 s, rising from 0 to 60 degrees over the first second
  const stroke = Array.from({ length: 61 }, (_, i) => [Number(((2 * i) / 60).toFixed(3)), Number((-3 + i / 10).toFixed(2)), 1]);
  const old = { ...defaultSection(), stroke, smoothing: 0 };
  delete old.elevation_along;
  const page = openDocument({ ...defaultPage("draw_path"), duration: 2, draw_path: { ...old, elevation: [[0, 1], [0, 60]] } });
  assert.ok(!("elevation" in page.draw_path));
  const [fractions, degrees] = page.draw_path.elevation_along;
  assert.equal(degrees[0], 0);
  assert.equal(degrees[degrees.length - 1], 60);
  assert.ok(Math.abs(fractions[degrees.indexOf(60)] - 0.5) < 0.02); // reached halfway along, as at 1 s of 2
  assert.equal(upgradeSection({ ...old, elevation: 15 }, 2).elevation_along, 15);
  assert.equal(upgradeSection({ ...old, stroke: [[0, 1, 1]], elevation: [[0, 1], [25, 60]] }, 2).elevation_along, 25);
});

test("clear leaves no path and the elevation flat, and keeps the settings", async () => {
  const page = { ...defaultPage(), draw_path: { ...defaultSection(), room: "room", elevation_along: [[0, 1], [0, 30]] } };
  const cleared = await clearTab(page, "draw_path");
  assert.deepEqual(cleared.draw_path, { source: "noise", room: "room", stroke: [], elevation_along: 0, speed: null, smoothing: 0.15 });
});

test("bad states are refused", () => {
  const good = tabState(defaultPage(), "draw_path");
  assert.throws(() => check({ ...good, source: "drums" }), /source/);
  assert.throws(() => check({ ...good, stroke: [[0, 1, 1], [-1, 1, 1]] }), /must not go back/);
  assert.throws(() => check({ ...good, stroke: [[0, 1]] }), /\[t, x, y\]/);
  assert.throws(() => check({ ...good, elevation: [[0], [1, 2]] }), /elevation/);
  assert.throws(() => check({ ...good, elevation_along: [[0], [1, 2]] }), /elevation/);
  assert.throws(() => check({ ...good, elevation_along: [[0, 2], [1, 2]] }), /fractions/);
  assert.throws(() => check({ ...good, speed: [[0, 1], [1, 0]] }), /speed/);
  assert.throws(() => check({ ...good, speed: [[0, 2], [1, 1]] }), /speed/);
  assert.throws(() => check({ ...good, smoothing: 2 }), /smoothing/);
});

test("the speed track draws the speed the path moves at, and stays on its plot", () => {
  // issue #131: a track down to 1/8 of the average drew speeds below the floor the
  // sound has (SLOWEST of the fastest), and a rescaled speed rose above 8
  const section = withSpeed(defaultSection(), [[0, 1 / 8], [0.45, 1 / 8], [0.55, 8], [1, 8]]);
  const drawn = speedPoints(section);
  assert.ok(drawn.every(([, speed]) => speed >= SPEED_RANGE[0] && speed <= SPEED_RANGE[1]));
  const path = timeline(section, 2);
  const length = pathLength(section);
  const at = (fraction) => {
    const i = drawn.findIndex(([f]) => f >= fraction);
    if (i <= 0) return drawn[Math.max(0, i)][1];
    const [[f0, s0], [f1, s1]] = [drawn[i - 1], drawn[i]];
    return 2 ** (Math.log2(s0) + ((fraction - f0) / (f1 - f0)) * (Math.log2(s1) - Math.log2(s0)));
  };
  for (let i = 1; i < path.points.length; i++) {
    const step = Math.hypot(path.points[i][0] - path.points[i - 1][0], path.points[i][1] - path.points[i - 1][1]);
    const dt = path.times[i] - path.times[i - 1];
    if (!(dt > 0) || !(step > 0)) continue;
    const heard = step / dt / (length / 2); // times the average speed
    const middle = (path.along[i] + path.along[i - 1]) / 2;
    assert.ok(Math.abs(Math.log2(heard / at(middle))) < 0.02, `at ${middle.toFixed(3)}: ${heard} heard, ${at(middle)} drawn`);
  }
});

test("the top view keeps the path out of the head, as the sound does", () => {
  const section = { ...defaultSection(), stroke: [[0, -1, 0], [1, 1, 0]], smoothing: 0 };
  const { points } = timeline(section, 2);
  assert.ok(points.every(([x, y]) => Math.hypot(x, y) >= MIN_DISTANCE - 1e-12));
});
