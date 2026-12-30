// The Draw path tab's state (docs/design/tabs/draw_path.md; sonore_sketch.draw_path
// is the Python half).
//
// A stroke is the pointer's positions on the top view as drawn, [[t, x, y],
// ...]: t in seconds from the stroke's start, x to the listener's right and
// y ahead, in meters. It keeps its own timing, stretched to the page's
// duration (draw_path.md, W6), unless a speed track is drawn: `speed` is null (the
// drawing's timing) or [fractions, speeds], relative speeds at fractions of
// the path's length from its start (draw_path.md, W7), 1 being the average, which the
// duration sets. The elevation is a track along the path too,
// `elevation_along`: a number of degrees or [fractions, degrees], from -40 to
// 90 (the measured range), so editing the speed does not move where on the
// path the elevation changes (issue #152; draw_path.md, W10 to W12). Sections
// saved before 2026-12-30 hold `elevation` over the page's time instead,
// which upgradeSection converts.
//
// No DOM here, so this file runs under `node --test`.

import { simplify, tidyPoints, valueAt } from "../draw_speech/model.js";

export const FORMAT = 1;
export const SOURCES = [
  ["noise", "Noise"],
  ["syllables", "Syllable train"],
  ["draw_speech", "Draw speech tab's sound"],
  ["file", "From a file…"],
];
export const ROOMS = [["dry", "dry"], ["room", "room (RT60 0.6 s)"]];
export const HALF_WIDTH = 4; // m: the top view spans -4..4 m both ways (sonore_sketch.draw_path.HALF_WIDTH)
export const MEASURED_DISTANCE = 1.4; // m, where MIT KEMAR was measured
export const MIN_DISTANCE = 0.25; // m from the head's center (sonore_sketch.draw_path.MIN_DISTANCE)
export const ELEVATION_RANGE = [-40, 90]; // degrees, the measured range
export const MAX_POINTS = 20000; // sonore_sketch.draw_path.MAX_POINTS
export const SLOWEST = 1 / 20; // of the speed track's fastest (draw_path.md, W8; sonore_sketch.draw_path.SLOWEST)
export const SPEED_RANGE = [1 / 8, 8]; // the track's range, times the average speed
const STEP = 0.01; // s (sonore_sketch.draw_path.STEP)
const SMOOTHING = 0.03; // s (sonore_sketch.draw_path.SMOOTHING)
export const SHAPE_SMOOTHING = 0.15; // m, the default (sonore_sketch.draw_path.SHAPE_SMOOTHING)
export const MAX_SHAPE_SMOOTHING = 0.5; // m (sonore_sketch.draw_path.MAX_SHAPE_SMOOTHING)
const SHAPE_STEP = 0.01; // m (sonore_sketch.draw_path.SHAPE_STEP)
const SPEED_TOLERANCE = 0.08; // octaves, how far a simplified speed curve may stray
export const ELEVATION_TOLERANCE = 1.5; // degrees, how far a simplified elevation track may stray (sonore_sketch.draw_path.ELEVATION_TOLERANCE)
const FRACTION_DIGITS = 4; // decimals a fraction of the path is saved with (sonore_sketch.draw_path.FRACTION_DIGITS)
const STEP_WIDTH = 1e-4; // of the path: a step where an old track changed during a pause (sonore_sketch.draw_path.STEP_WIDTH)

// The starting path: a source passing in front from left to right, 1.2 m
// ahead at its nearest, at an even pace over 2 s of drawing.
function startingStroke() {
  const stroke = [];
  for (let i = 0; i <= 60; i++) {
    const fraction = i / 60;
    const x = -3 + 6 * fraction;
    const y = 1.2 + 0.6 * (2 * fraction - 1) ** 2;
    stroke.push([Number((2 * fraction).toFixed(3)), Number(x.toFixed(2)), Number(y.toFixed(2))]);
  }
  return stroke;
}

export function defaultSection() {
  return { source: "noise", room: "dry", stroke: startingStroke(), elevation_along: 0, speed: null, smoothing: SHAPE_SMOOTHING };
}

// A point on the top view as kept in a stroke: time to the millisecond,
// positions to the centimeter.
export function strokePoint(t, x, y) {
  return [Number(t.toFixed(3)), Number(x.toFixed(2)), Number(y.toFixed(2))];
}

// The elevation track's breakpoints, [[fraction, degrees], ...] along the
// path, from 0 to 1.
export function elevationPoints(section) {
  const { elevation_along: elevation = 0 } = section;
  if (typeof elevation === "number") return [[0, elevation], [1, elevation]];
  return elevation[0].map((fraction, i) => [fraction, elevation[1][i]]);
}

const clampElevation = (degrees) => Math.min(ELEVATION_RANGE[1], Math.max(ELEVATION_RANGE[0], degrees));

export function withElevation(section, breakpoints) {
  const clamped = breakpoints.map(([fraction, degrees]) => [Math.min(1, Math.max(0, fraction)), clampElevation(degrees)]);
  const tidy = tidyPoints(clamped);
  if (tidy.every(([, degrees]) => degrees === tidy[0][1])) return { ...section, elevation_along: tidy[0][1] };
  return { ...section, elevation_along: [tidy.map(([fraction]) => fraction), tidy.map(([, degrees]) => degrees)] };
}

// The elevation at `fraction` of the path.
export function elevationAt(section, fraction) {
  return valueAt(elevationPoints(section), fraction);
}

// A section saved before 2026-12-30, whose `elevation` is over the page's
// time, with the track laid along the path instead (draw_path.md, W11). The
// sound reads the elevation only at the smoothed path's points, so the old
// track is read at each of them and put at that point's fraction of the
// path, then simplified as a drawn elevation stroke is, to within
// ELEVATION_TOLERANCE. Two cases cannot be kept: where the drawing pauses
// (no speed track), the sound stands still while time passes, so an
// elevation that changed during the pause becomes a step STEP_WIDTH of the
// path wide; and a path of length 0 takes the old track's first value.
// sonore_sketch.draw_path.upgrade does the same.
export function upgradeSection(section, duration) {
  if (!section || !("elevation" in section)) return section;
  const { elevation: old, ...upgraded } = section;
  if (typeof old === "number") return { ...upgraded, elevation_along: old };
  const oldPoints = Array.isArray(old) && Array.isArray(old[0]) && Array.isArray(old[1]) ? old[0].map((t, i) => [t, old[1][i]]) : null;
  if (!oldPoints?.length || !oldPoints.flat().every(Number.isFinite)) return section; // check() says what is wrong
  const oldAt = (t) => clampElevation(valueAtSorted(oldPoints, t));
  const first = round2(oldAt(0));
  const stroke = Array.isArray(upgraded.stroke) ? upgraded.stroke : [];
  if (!stroke.length || !(pathLength(upgraded) > 0)) return { ...upgraded, elevation_along: first };
  const { times, along } = timeline(upgraded, duration);
  const points = [];
  for (let index = 0; index < times.length; ) {
    // a run of points at one place: the value on reaching it, and after it
    let end = index;
    while (end + 1 < times.length && along[end + 1] === along[index]) end++;
    const fraction = along[index];
    if (!points.length || fraction > points[points.length - 1][0]) {
      points.push([fraction, oldAt(times[index])]);
      const after = oldAt(times[end]);
      if (after !== points[points.length - 1][1]) points.push([fraction + STEP_WIDTH, after]);
    }
    index = end + 1;
  }
  const track = simplify(points.map(([fraction, value]) => [Math.min(1, fraction), value]), ELEVATION_TOLERANCE);
  const tidy = [];
  for (const [fraction, value] of track) {
    const rounded = [roundTo(fraction, FRACTION_DIGITS), round2(value)];
    if (tidy.length && tidy[tidy.length - 1][0] === rounded[0]) tidy[tidy.length - 1] = rounded;
    else tidy.push(rounded);
  }
  if (tidy.every(([, value]) => value === tidy[0][1])) return { ...upgraded, elevation_along: tidy[0][1] };
  return { ...upgraded, elevation_along: [tidy.map(([fraction]) => fraction), tidy.map(([, value]) => value)] };
}

const roundTo = (value, digits) => Number(value.toFixed(digits));
const round2 = (value) => roundTo(value, 2);

// numpy's interp on breakpoints sorted by time, as the old track was read:
// linear between them, held beyond the ends.
function valueAtSorted(points, t) {
  const sorted = [...points].sort((a, b) => a[0] - b[0]);
  return valueAt(sorted, t);
}

// --- the path in time ------------------------------------------------------------

// The stroke put every 10 ms and smoothed with a 30 ms Gaussian, then its
// shape smoothed with a 15 cm Gaussian along the path, as
// sonore_sketch.draw_path.smoothed does (scipy's gaussian_filter1d, mode
// "nearest"): its times from 0 and its [x, y] points.
export function smoothed(stroke, shape = SHAPE_SMOOTHING) {
  if (!stroke.length) return { times: [], points: [] };
  const first = stroke[0][0];
  const span = stroke[stroke.length - 1][0] - first;
  if (span <= 0) return { times: [0], points: [stroke[stroke.length - 1].slice(1)] };
  // where the pointer reported two positions at one time, the later one stands
  const kept = stroke.filter((point, i) => i === stroke.length - 1 || stroke[i + 1][0] > point[0]);
  const grid = [];
  for (let i = 0; i * STEP < span + STEP / 2; i++) grid.push(i * STEP);
  let j = 1;
  const resampled = grid.map((t) => {
    const strokeTime = first + t;
    while (j < kept.length - 1 && kept[j][0] < strokeTime) j++;
    const [t0, x0, y0] = kept[j - 1];
    const [t1, x1, y1] = kept[j];
    const fraction = strokeTime <= t0 ? 0 : strokeTime >= t1 ? 1 : (strokeTime - t0) / (t1 - t0);
    return [x0 + (x1 - x0) * fraction, y0 + (y1 - y0) * fraction];
  });
  return { times: grid, points: smoothShape(gaussian(resampled, SMOOTHING / STEP), shape) };
}

// scipy's gaussian_filter1d on [x, y] points, mode "nearest", truncated at 4 SDs.
function gaussian(values, sigma) {
  const radius = Math.floor(4 * sigma + 0.5);
  const weights = Array.from({ length: 2 * radius + 1 }, (_, k) => Math.exp(-0.5 * ((k - radius) / sigma) ** 2));
  const total = weights.reduce((a, b) => a + b, 0);
  return values.map((_, i) => {
    let x = 0;
    let y = 0;
    weights.forEach((weight, k) => {
      const [px, py] = values[Math.min(values.length - 1, Math.max(0, i + k - radius))];
      x += weight * px;
      y += weight * py;
    });
    return [x / total, y / total];
  });
}

// Linear interpolation of `ys` (numbers or [x, y]) over increasing `xs` at `at`, held beyond the ends.
function interpolate(at, xs, ys) {
  let j = 1;
  return at.map((a) => {
    if (a <= xs[0]) return ys[0];
    if (a >= xs[xs.length - 1]) return ys[ys.length - 1];
    while (xs[j] < a) j++;
    const part = (a - xs[j - 1]) / (xs[j] - xs[j - 1]);
    return [0, 1].map((k) => ys[j - 1][k] + (ys[j][k] - ys[j - 1][k]) * part);
  });
}

// Each point moved to a Gaussian average of the path around it, 15 cm wide
// along it, at the same distance along the path (sonore_sketch.draw_path.smooth_shape).
function smoothShape(points, width) {
  const along = distances(points);
  const length = along[along.length - 1];
  if (!(length > 0 && width > 0)) return points;
  // evenly spaced from end to end, at most SHAPE_STEP apart
  const count = Math.ceil(length / SHAPE_STEP) + 1;
  const grid = Array.from({ length: count }, (_, i) => (length * i) / (count - 1));
  const spacing = grid[1] - grid[0];
  const even = interpolate(grid, along, points);
  // mirrored through each end point, so a straight end stays where it was drawn
  const pad = Math.min(even.length - 1, Math.floor((4 * width) / spacing + 0.5));
  const mirror = (end, k) => [2 * end[0] - even[k][0], 2 * end[1] - even[k][1]];
  const before = Array.from({ length: pad }, (_, i) => mirror(even[0], pad - i));
  const after = Array.from({ length: pad }, (_, i) => mirror(even[even.length - 1], even.length - 2 - i));
  const shape = gaussian([...before, ...even, ...after], width / spacing).slice(pad, pad + even.length);
  return interpolate(along, grid, shape);

}

// The section's stroke, smoothed with its own shape smoothing.
const smoothedPath = (section) => smoothed(section.stroke, section.smoothing ?? SHAPE_SMOOTHING);

// Each point's distance along the path from its start, in meters.
function distances(points) {
  const along = [0];
  for (let i = 1; i < points.length; i++) along.push(along[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  return along;
}

export function pathLength(section) {
  const along = distances(smoothedPath(section).points);
  return along[along.length - 1] ?? 0;
}

// The speed track's breakpoints, [[fraction, speed], ...]: the stored track,
// or the speed the stroke was drawn at, against the fraction of the path
// covered, relative to its average.
export function speedPoints(section) {
  if (section.speed) {
    // drawn as heard: the sound never moves slower than SLOWEST of the fastest (issue #131)
    const fastest = Math.max(...section.speed[1]);
    return section.speed[0].map((fraction, i) => [fraction, Math.max(section.speed[1][i], SLOWEST * fastest)]);
  }
  const { times, points } = smoothedPath(section);
  const along = distances(points);
  const length = along[along.length - 1] ?? 0;
  if (!(length > 0)) return [[0, 1], [1, 1]];
  const average = length / times[times.length - 1];
  const drawn = [];
  for (let i = 1; i < points.length; i++) {
    const speed = (along[i] - along[i - 1]) / STEP / average;
    if (speed > 0) drawn.push([(along[i] + along[i - 1]) / 2 / length, Math.log2(clampSpeed(speed))]);
  }
  if (!drawn.length) return [[0, 1], [1, 1]];
  const ends = [[0, drawn[0][1]], ...drawn, [1, drawn[drawn.length - 1][1]]];
  return simplifyLog(ends).map(([fraction, octaves]) => [fraction, 2 ** octaves]);
}

const clampSpeed = (speed) => Math.min(SPEED_RANGE[1], Math.max(SPEED_RANGE[0], speed));

function simplifyLog(points) {
  return simplify(points, SPEED_TOLERANCE).map(([fraction, octaves]) => [Number(fraction.toFixed(4)), Number(octaves.toFixed(3))]);
}

// Relative speed at `fraction` of the path, interpolated on a log scale and
// kept at least SLOWEST of the fastest, as sonore_sketch.draw_path does.
function speedAt(breakpoints, fraction) {
  const octaves = valueAt(breakpoints.map(([f, speed]) => [f, Math.log2(speed)]), fraction);
  const fastest = Math.max(...breakpoints.map(([, speed]) => speed));
  return Math.max(2 ** octaves, SLOWEST * fastest);
}

// The section with the speed track set to `breakpoints` [[fraction, speed],
// ...], rescaled so that 1 is the average: the duration fixes the average
// speed, so only the shape counts. Each speed is kept at least SLOWEST of
// the fastest, as the sound moves, and within the track's range after the
// rescaling, so the track draws the speed heard and stays on its plot
// (issue #131: 0.52 m/s was drawn where the sound moved at 1.59, and a
// stored 10.46 was drawn above the top).
export function withSpeed(section, breakpoints) {
  let tidy = tidyPoints(breakpoints.map(([fraction, speed]) => [Math.min(1, Math.max(0, fraction)), clampSpeed(speed)]));
  const samples = 400;
  for (let pass = 0; pass < 16; pass++) {
    const fastest = Math.max(...tidy.map(([, speed]) => speed));
    const floored = tidy.map(([fraction, speed]) => [fraction, Math.max(speed, SLOWEST * fastest)]);
    let slowness = 0; // the mean of 1 / speed over the path, which sets the trip's time
    for (let i = 0; i < samples; i++) slowness += 1 / speedAt(floored, (i + 0.5) / samples) / samples;
    const scaled = floored.map(([fraction, speed]) => [fraction, speed * slowness]);
    tidy = scaled.map(([fraction, speed]) => [fraction, clampSpeed(speed)]);
    if (scaled.every(([, speed], i) => speed === tidy[i][1])) break;
  }
  const rounded = tidy.map(([fraction, speed]) => [fraction, Number(speed.toPrecision(4))]);
  return { ...section, speed: [rounded.map(([fraction]) => fraction), rounded.map(([, speed]) => speed)] };
}

// Points kept at least MIN_DISTANCE from the head's center, in the same
// direction (straight ahead at the center), as sonore_sketch.draw_path.trajectory
// keeps them; the timing is taken on the drawn points, as there.
function outside(points) {
  return points.map(([x, y]) => {
    const distance = Math.hypot(x, y);
    if (distance >= MIN_DISTANCE) return [x, y];
    if (distance === 0) return [0, MIN_DISTANCE];
    return [(x / distance) * MIN_DISTANCE, (y / distance) * MIN_DISTANCE];
  });
}

// The path in page time: [times, points] on the smoothed stroke, as
// sonore_sketch.draw_path.trajectory makes them before the elevation, kept
// out of the head as there, so the top view shows the path heard (issue #131).
export function timeline(section, duration) {
  const { times, points } = smoothedPath(section);
  if (!points.length) return { times: [], points: [] };
  const along = distances(points);
  const length = along[along.length - 1];
  if (section.speed && length > 0) {
    const breakpoints = speedPoints(section);
    const out = [0];
    for (let i = 1; i < points.length; i++) {
      const middle = (along[i] + along[i - 1]) / 2 / length;
      out.push(out[i - 1] + (along[i] - along[i - 1]) / speedAt(breakpoints, middle));
    }
    return { times: out.map((t) => (t / out[out.length - 1]) * duration), points: outside(points), along: along.map((d) => d / length) };
  }
  const span = times[times.length - 1];
  if (!(span > 0)) return { times: [0, duration], points: outside([points[0], points[0]]), along: [0, 1] };
  return { times: times.map((t) => (t / span) * duration), points: outside(points), along: length > 0 ? along.map((d) => d / length) : along.map(() => 0) };
}

// Where the path is at page time `t`, and how far along it, as a fraction.
export function positionAt(path, t) {
  const { times, points, along } = path;
  if (!points.length) return null;
  let i = 1;
  while (i < times.length - 1 && times[i] < t) i++;
  const span = times[i] - times[i - 1];
  const fraction = span > 0 ? Math.min(1, Math.max(0, (t - times[i - 1]) / span)) : 1;
  const mix = (a, b) => a + (b - a) * fraction;
  return { point: [mix(points[i - 1][0], points[i][0]), mix(points[i - 1][1], points[i][1])], along: mix(along[i - 1], along[i]) };
}

// The point `fraction` of the way along the path.
export function pointAlong(path, fraction) {
  const { points, along } = path;
  if (!points.length) return null;
  let i = 1;
  while (i < along.length - 1 && along[i] < fraction) i++;
  const span = along[i] - along[i - 1];
  const part = span > 0 ? Math.min(1, Math.max(0, (fraction - along[i - 1]) / span)) : 1;
  return [points[i - 1][0] + (points[i][0] - points[i - 1][0]) * part, points[i - 1][1] + (points[i][1] - points[i - 1][1]) * part];
}

// Raise an Error saying what is wrong with a state from a file or a link;
// sonore_sketch.draw_path.check checks the same.
export function check(state) {
  if (!state || state.draw_path !== FORMAT) throw new Error(`not a Draw path state of format ${FORMAT}`);
  if (!SOURCES.some(([id]) => id === state.source)) throw new Error(`the path's source must be one of ${SOURCES.map(([id]) => id).join(", ")}`);
  if (!ROOMS.some(([id]) => id === state.room)) throw new Error(`the path's room must be one of ${ROOMS.map(([id]) => id).join(", ")}`);
  const { stroke } = state;
  if (!Array.isArray(stroke) || stroke.length > MAX_POINTS) throw new Error(`the path's stroke must be a list of at most ${MAX_POINTS} points`);
  for (const [i, point] of stroke.entries()) {
    if (!(Array.isArray(point) && point.length === 3 && point.every(Number.isFinite))) throw new Error("each point of the path's stroke must be [t, x, y]");
    if (i && point[0] < stroke[i - 1][0]) throw new Error("the path's stroke times must not go back");
  }
  const { smoothing = SHAPE_SMOOTHING } = state;
  if (!(Number.isFinite(smoothing) && smoothing >= 0 && smoothing <= MAX_SHAPE_SMOOTHING)) {
    throw new Error(`the path's smoothing must be a width from 0 to ${MAX_SHAPE_SMOOTHING} m`);
  }
  const { speed = null } = state;
  if (speed !== null) {
    const valid =
      Array.isArray(speed) && speed.length === 2 && Array.isArray(speed[0]) && Array.isArray(speed[1]) &&
      speed[0].length === speed[1].length && speed[0].length > 0 && speed.flat().every(Number.isFinite) &&
      speed[0].every((fraction) => fraction >= 0 && fraction <= 1) && speed[1].every((value) => value > 0);
    if (!valid) throw new Error("the path's speed must be null or [fractions, speeds]");
  }
  const isTrack = (value) =>
    Array.isArray(value) && value.length === 2 && Array.isArray(value[0]) && Array.isArray(value[1]) &&
    value[0].length === value[1].length && value[0].length > 0 && value.flat().every(Number.isFinite);
  const isNumber = (value) => typeof value === "number" && Number.isFinite(value);
  if ("elevation" in state && !(isNumber(state.elevation) || isTrack(state.elevation))) {
    throw new Error("the path's elevation must be a number or [times, degrees]");
  }
  const { elevation_along: along = 0 } = state;
  if (!(isNumber(along) || (isTrack(along) && along[0].every((fraction) => fraction >= 0 && fraction <= 1)))) {
    throw new Error("the path's elevation must be a number or [fractions, degrees], fractions of the path from 0 to 1");
  }
  return state;
}
