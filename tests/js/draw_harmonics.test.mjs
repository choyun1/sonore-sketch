import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { test } from "node:test";

import { clearTab, defaultPage, openDocument, tabState } from "../../app/document.js";
import { toPlayback } from "../../app/audio.js";
import {
  F0_RANGE, FLOOR_DB, INSTRUMENTS, MAX_HARMONICS, MIDDLE_C, PHASES, SHAPES, check, drawOnBars, heardCount, levelFrom, schwaLevels, withCount, withF0, withShape,
} from "../../app/draw_harmonics/model.js";
import { tabFromHash } from "../../app/share.js";

function python(code) {
  return execFileSync("python", ["-c", `import sys; sys.path.insert(0, "src")\nimport json\nfrom sonore_sketch import draw_harmonics\n${code}`], { encoding: "utf8" }).trim();
}

test("the ranges and phases are the Python half's", () => {
  const theirs = JSON.parse(python(
    "print(json.dumps([draw_harmonics.MAX_HARMONICS, list(draw_harmonics.F0_RANGE), draw_harmonics.FLOOR_DB, list(draw_harmonics.PHASES)]))",
  ));
  assert.deepEqual(theirs, [MAX_HARMONICS, F0_RANGE, FLOOR_DB, Object.keys(PHASES)]);
});

test("the tab starts on a schwa: 40 harmonics of 100 Hz, its F1 at the 5th harmonic, in cosine phase, at 2 s", () => {
  const state = tabState(defaultPage("draw_harmonics"), "draw_harmonics");
  assert.equal(state.draw_harmonics, 1);
  assert.equal(state.duration, 2);
  assert.equal(state.f0, 100);
  assert.equal(state.levels_db.length, 40);
  assert.equal(state.phases, "cosine");
  assert.equal(state.levels_db[4], 0); // 500 Hz, F1, the strongest
  assert.ok(state.levels_db[14] > state.levels_db[11] && state.levels_db[14] > state.levels_db[18]); // F2 at 1500 Hz is a peak
  assert.ok(check(state));
});

test("the schwa's levels are what tools/measure_draw_harmonics.py prints (Q7)", () => {
  const printed = [-12, -10, -11, -9, 0, -12, -19, -23, -26, -28, -29, -28, -27, -23, -17, -25, -31, -35, -38, -39];
  assert.deepEqual(schwaLevels(100, 20).map(Math.round), printed);
});

test("every shape is a valid section, and the instruments are at middle C", () => {
  const start = defaultPage("draw_harmonics").draw_harmonics;
  for (const shape of Object.keys(SHAPES)) {
    const section = withShape(start, shape);
    assert.ok(check(section), shape);
    if (shape in INSTRUMENTS) assert.equal(section.f0, MIDDLE_C, shape);
  }
  assert.equal(withShape(start, "clarinet").levels_db[1], -37); // the clarinet's weak 2nd harmonic
  assert.equal(withShape(start, "diapason").levels_db.length, 11); // all the paper lists
  assert.deepEqual(withShape(start, "missing").levels_db.slice(0, 4), [null, null, null, 0]);
  assert.equal(withShape(start, "flat").levels_db.length, 40); // a textbook shape keeps the number of harmonics
});

test("drawing across the bars sets each bar on the line, and below the axis switches bars off", () => {
  const levels = Array(10).fill(-30);
  assert.deepEqual(drawOnBars(levels, [2, 0], [4, -20]), [-30, -30, 0, -10, -20, -30, -30, -30, -30, -30]);
  assert.deepEqual(drawOnBars(levels, [6, -61], [5, -61]).slice(4, 8), [-30, null, null, -30]);
  assert.equal(levelFrom(-Infinity), null);
  assert.equal(levelFrom(5), 0);
});

test("harmonics at or above 8 kHz or Nyquist are not heard, as in Python", () => {
  for (const [f0, count, fs] of [[100, 40, 16000], [1000, 12, 16000], [261.6, 30, 16000], [2000, 64, 8000]]) {
    const theirs = Number(python(`print(draw_harmonics.heard({"f0": ${f0}, "fs": ${fs}, "levels_db": [0] * ${count}}))`));
    assert.equal(heardCount(f0, count, fs), theirs, `${f0} Hz`);
  }
});

test("the number of harmonics and the F0 stay in range", () => {
  const section = defaultPage("draw_harmonics").draw_harmonics;
  assert.equal(withCount(section, 100).levels_db.length, MAX_HARMONICS);
  assert.deepEqual(withCount(section, 42).levels_db.slice(40), [null, null]);
  assert.equal(withF0(section, 10).f0, F0_RANGE[0]);
  assert.throws(() => check({ ...section, levels_db: [1] }), /levels_db/);
  assert.throws(() => check({ ...section, phases: "zigzag" }), /phases/);
});

test("Clear goes flat at 0 dB, keeping the F0 and the number of harmonics", async () => {
  const page = { ...defaultPage("draw_harmonics"), draw_harmonics: withShape(defaultPage().draw_harmonics, "violin") };
  const cleared = (await clearTab(page, "draw_harmonics")).draw_harmonics;
  assert.equal(cleared.f0, MIDDLE_C);
  assert.deepEqual(cleared.levels_db, Array(30).fill(0));
});

test("a saved page without the tab opens with its starting section, and #tab=draw-harmonics opens it", () => {
  const { draw_harmonics: _dropped, ...old } = defaultPage("draw_harmonics");
  assert.deepEqual(openDocument(old).draw_harmonics, defaultPage().draw_harmonics);
  assert.equal(tabFromHash("#tab=draw-harmonics"), "draw_harmonics");
});

test("a sound with an RMS to play at plays there, not at the usual peak", () => {
  const samples = Float32Array.from({ length: 1000 }, (_, i) => Math.SQRT2 * Math.sin((2 * Math.PI * i) / 50)); // RMS 1
  const played = toPlayback(samples, null, -22);
  const rms = Math.sqrt(played.reduce((sum, value) => sum + value * value, 0) / played.length);
  assert.ok(Math.abs(20 * Math.log10(rms) + 22) < 0.01);
  const usual = toPlayback(samples);
  assert.ok(Math.abs(Math.max(...usual.map(Math.abs)) - 10 ** (-1 / 20)) < 1e-6);
});
