// The Draw harmonics tab's state (docs/design/tabs/draw_harmonics.md;
// sonore_sketch.draw_harmonics is the Python half).
//
// A steady harmonic complex: an F0, one level per harmonic in dB from
// FLOOR_DB to 0 (null for a harmonic switched off), the phases (one of
// sonore's presets) and the seed for random phases. The levels belong to
// the harmonic numbers, not to frequencies, so a new F0 moves the whole
// shape with the pitch (H2).
//
// No DOM here, so this file runs under `node --test`.

export const FORMAT = 1;
export const MAX_HARMONICS = 64; // few enough to draw across on a phone (H3)
export const F0_RANGE = [50, 2000]; // Hz (H3)
export const FLOOR_DB = -60; // the bars' axis; below it a harmonic is off (H4)
export const F_TOP = 8000; // Hz: harmonics at or above it (or Nyquist) are left out
export const MIDDLE_C = 261.6; // Hz, the note the instruments were measured at (Q6)

export const PHASES = {
  cosine: "Cosine",
  sine: "Sine",
  alternating: "Alternating",
  random: "Random",
  "schroeder+": "Schroeder +",
  "schroeder-": "Schroeder −",
};

const round = (value, digits) => Number(value.toFixed(digits));
const clampLevel = (value) => round(Math.min(0, Math.max(FLOOR_DB, value)), 1);

// The schwa (Q7): Draw speech's neutral vowel (F1-F5 at 500 to 4500 Hz with
// its default bandwidths, the resonances of a uniform tube) made as Draw a
// voice makes its vowel curves (draw_voice/model.js, vowelCurve: resonances
// in cascade and a -6 dB per octave slope above 200 Hz), read at the
// harmonics of `f0`, its strongest harmonic at 0 dB, held at FLOOR_DB.
const SCHWA = { formants: [500, 1500, 2500, 3500, 4500], widths: [60, 90, 150, 200, 250] };
export function schwaLevels(f0 = 100, count = 40) {
  const db = Array.from({ length: count }, (_, k) => {
    const frequency = (k + 1) * f0;
    let level = -6 * Math.log2(Math.max(frequency, 200) / 200);
    SCHWA.formants.forEach((centre, j) => {
      const sigma = Math.PI * SCHWA.widths[j];
      const omega = 2 * Math.PI * centre;
      const w = 2 * Math.PI * frequency;
      level += 20 * Math.log10((sigma ** 2 + omega ** 2) / Math.hypot(sigma, w - omega) / Math.hypot(sigma, w + omega));
    });
    return level;
  });
  const peak = Math.max(...db);
  return db.map((level) => clampLevel(level - peak));
}

// Instruments at middle C (Q6), dB below the strongest harmonic, null where
// below -60 dB. Flute, clarinet, trumpet and violin: measured from the
// University of Iowa Musical Instrument Samples (Fritts; anechoic,
// mezzo-forte) by tools/measure_instrument_spectra.py, harmonics 1 to 30.
// Diapason: the sound pressure levels of middle C of the Great #1 Diapason
// of Yale's Newberry Memorial organ (Harrison & Thompson-Allen, 1998,
// Table II), harmonics 1 to 11, all the paper lists. One note, one player or
// pipe, one dynamic each: an instrument's spectrum changes with pitch and
// loudness.
const _ = null;
export const INSTRUMENTS = {
  flute: ["Flute", [0, 0, -2, -5, -20, -7, -10, -11, -15, -20, -24, -33, -36, -43, -44, -40, -39, -40, -41, -42, -43, -49, -48, -47, -45, -46, -47, -46, -49, -51]],
  clarinet: ["Clarinet", [0, -37, -2, -21, -12, -23, -25, -36, -41, -40, -41, -34, -42, -36, -48, -46, -58, -56, -54, -52, -50, -49, -58, _, _, -59, -54, -58, _, _]],
  trumpet: ["Trumpet", [-23, -10, -7, -3, 0, -3, -5, -10, -12, -16, -18, -21, -25, -28, -31, -32, -36, -37, -39, -40, -42, -44, -46, -48, -51, -53, -55, -56, -59, _]],
  violin: ["Violin", [-3, -16, 0, -31, -22, -13, -29, -9, -24, -20, -17, -24, -25, -25, -24, -32, -46, -34, -46, -40, -47, -48, -45, -53, -52, -59, -51, _, -55, _]],
  diapason: ["Organ diapason", [0, -1, -16, -24, -22, -36, -32, -43, -50, -47, -44]],
};

// Textbook shapes at the section's own F0 and number of harmonics.
export const TEXTBOOK = {
  flat: ["Flat", (count) => Array(count).fill(0)],
  sawtooth: ["1/n (sawtooth)", (count) => Array.from({ length: count }, (_, k) => clampLevel(-20 * Math.log10(k + 1)))],
  odd: ["Odd only (square)", (count) => Array.from({ length: count }, (_, k) => (k % 2 ? null : clampLevel(-20 * Math.log10(k + 1))))],
  missing: ["No fundamental (1-3 off)", (count) => Array.from({ length: count }, (_, k) => (k < 3 ? null : 0))],
  one_up: ["5th harmonic up", (count) => Array.from({ length: count }, (_, k) => (k === 4 ? 0 : -30))],
};

// The Shape menu (H5): the schwa, the instruments, then the textbook shapes.
export const SHAPES = {
  schwa: "Schwa, 100 Hz",
  ...Object.fromEntries(Object.entries(INSTRUMENTS).map(([id, [name]]) => [id, `${name}, C4`])),
  ...Object.fromEntries(Object.entries(TEXTBOOK).map(([id, [name]]) => [id, name])),
};

// `section` set to a shape: the schwa and the instruments bring their own F0
// and number of harmonics; a textbook shape keeps the section's.
export function withShape(section, shape) {
  if (shape === "schwa") return { ...section, f0: 100, levels_db: schwaLevels(100, 40) };
  if (shape in INSTRUMENTS) return { ...section, f0: MIDDLE_C, levels_db: [...INSTRUMENTS[shape][1]] };
  if (shape in TEXTBOOK) return { ...section, levels_db: TEXTBOOK[shape][1](section.levels_db.length) };
  throw new Error(`unknown shape ${shape}`);
}

export function defaultSection() {
  return withShape({ phases: "cosine", seed: 1, f0: 100, levels_db: [] }, "schwa");
}

// Clear (document.js): every harmonic at 0 dB, a flat buzz to draw on.
export function clearedSection(section) {
  return withShape(section, "flat");
}

// How many harmonics, from the first, are heard: below F_TOP and Nyquist
// (sonore_sketch.draw_harmonics.heard).
export function heardCount(f0, count, fs) {
  const top = Math.min(F_TOP, fs / 2);
  let heard = 0;
  for (let n = 1; n <= count; n += 1) if (n * f0 < top) heard = n;
  return heard;
}

// `section` with `count` harmonics: added ones are off, removed ones go.
export function withCount(section, count) {
  const n = Math.min(MAX_HARMONICS, Math.max(1, Math.round(count)));
  const levels = section.levels_db.slice(0, n);
  while (levels.length < n) levels.push(null);
  return { ...section, levels_db: levels };
}

// `section` with a new F0, held in range, to 0.1 Hz.
export function withF0(section, f0) {
  return { ...section, f0: round(Math.min(F0_RANGE[1], Math.max(F0_RANGE[0], f0)), 1) };
}

// A level from the pointer's height: null below the axis (the "off" strip),
// else held on the axis, to 0.1 dB.
export function levelFrom(db) {
  return db < FLOOR_DB ? null : clampLevel(db);
}

// Levels drawn over from one pointer position to the next, each
// [harmonic index (fractional, 0 for the first), level in dB]: every bar
// between them takes the height of the straight line joining the two, as
// on Draw a room's curve.
export function drawOnBars(levels, from, to) {
  const [[x0, y0], [x1, y1]] = from[0] <= to[0] ? [from, to] : [to, from];
  return levels.map((level, k) => {
    if (k < Math.ceil(x0 - 0.5) || k > Math.floor(x1 + 0.5)) return level;
    const w = x1 === x0 ? 1 : Math.min(1, Math.max(0, (k - x0) / (x1 - x0)));
    return levelFrom(y0 + w * (y1 - y0));
  });
}

// Raise an Error saying what is wrong with a section from a file or a link;
// sonore_sketch.draw_harmonics.check does the same in Python.
export function check(state) {
  const { f0, levels_db: levels, phases, seed } = state;
  if (!(Number.isFinite(f0) && f0 >= F0_RANGE[0] && f0 <= F0_RANGE[1])) throw new Error(`f0 must be from ${F0_RANGE[0]} to ${F0_RANGE[1]} Hz`);
  const fine = (level) => level === null || (Number.isFinite(level) && level >= FLOOR_DB && level <= 0);
  if (!(Array.isArray(levels) && levels.length >= 1 && levels.length <= MAX_HARMONICS && levels.every(fine))) {
    throw new Error(`levels_db must be 1 to ${MAX_HARMONICS} levels from ${FLOOR_DB} to 0 dB, or null for off`);
  }
  if (!(phases in PHASES)) throw new Error(`phases must be one of ${Object.keys(PHASES).join(", ")}`);
  if (!(Number.isInteger(seed) && seed >= 0)) throw new Error("seed must be a whole number from 0 up");
  return state;
}
