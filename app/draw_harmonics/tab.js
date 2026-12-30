// The Draw harmonics tab: a steady harmonic complex with a bar for the level
// of each harmonic, drawn as one would set a graphic equalizer, heard
// through sonore's harmonic_complex (docs/design/tabs/draw_harmonics.md).
//
// The Harmonics box holds the bars (dragging across them sets each bar the
// pointer passes; below the axis is "off") and three periods of the result's
// waveform, on a fixed scale, so the phases' effect on its peak shows. The
// Result box holds the result's spectrogram. The sound plays at one RMS
// rather than at one peak, so changing the phases does not change how loud
// it is (draw_harmonics.md, H6).

import {
  drawBorder,
  drawPlayhead,
  drawTitle,
  drawValueTicks,
  fitCanvasInCssPixels,
  logSpectrogramPlot,
  pointerPosition,
  soundSeconds,
  drawAxisName,
} from "../plot.js";
import { typedNumber } from "../draw_spectrogram/model.js";
import { numberBox } from "../numberbox.js";
import { randomSeed } from "../seed.js";
import {
  F0_RANGE,
  FLOOR_DB,
  MAX_HARMONICS,
  PHASES,
  SHAPES,
  drawOnBars,
  heardCount,
  levelFrom,
  withCount,
  withF0,
  withShape,
} from "./model.js";

const BARS_MARGIN = { left: 52, right: 10, top: 22, bottom: 34 };
const OFF_STRIP = 16; // px under the axis: a bar drawn into it is off
const LEVEL_TICKS = [0, -10, -20, -30, -40, -50, -60];
const WAVE_MARGIN = { left: 52, right: 10, top: 22, bottom: 8 };
const MARGIN = { left: 52, right: 10, top: 6, bottom: 20 };
const F_LO = 50; // Hz, the spectrogram's range
const F_HI = 8000;
const PERIODS = 3;

export function createDrawHarmonicsTab(root, { commit }) {
  let state = null;
  let sound = null;
  let playhead = null;
  let edited = null; // the levels while a stroke is drawn
  let last = null; // [harmonic index, dB] of the last pointer position
  let hover = null; // the harmonic index under the pointer

  root.innerHTML = `
    <div class="draw-harmonics-body">
      <div class="paint-area">
        <section class="panel-box design-box">
          <h3 class="panel-group" title="The level of each harmonic">Harmonics</h3>
          <div class="panel-stack">
            <canvas class="bars" title="Drag across the bars to set each harmonic's level; drag below the axis to switch a harmonic off"></canvas>
            <canvas class="periods" title="Three periods of the result's waveform, on the scale it plays at: the dashed lines are full scale"></canvas>
          </div>
        </section>
        <section class="panel-box result-box">
          <h3 class="panel-group" title="What came out">Result</h3>
          <div class="panel-stack">
            <canvas class="result-stft" title="The result's spectrogram (5 ms window) on a log-frequency axis"></canvas>
          </div>
        </section>
      </div>
      <aside class="side">
        <fieldset><legend>Tone</legend>
          <label class="field knob" title="The fundamental frequency: every harmonic keeps its level and moves with it"><span class="knob-name">F0</span> <span class="unit">Hz</span>
            <input type="range" class="f0" min="${Math.log(F0_RANGE[0])}" max="${Math.log(F0_RANGE[1])}" step="any"></label>
          <label class="field" title="How many harmonics have a bar, up to ${MAX_HARMONICS}; those at or above 8 kHz are left out">Harmonics
            <input type="number" class="count" min="1" max="${MAX_HARMONICS}" step="1"></label>
          <label class="field" title="Set the bars to one of these shapes: a schwa, instruments at middle C (C4) measured from recordings, or textbook shapes; the schwa and the instruments set the F0 too">Shape
            <select class="shape">
              <option value="" selected>Choose a shape…</option>
              ${Object.entries(SHAPES).map(([id, name]) => `<option value="${id}">${name}</option>`).join("")}
            </select></label>
        </fieldset>
        <fieldset><legend>Phases</legend>
          <label class="field" title="The harmonics' starting phases: cosine makes one sharp pulse a period, Schroeder a flat sweep; the spectrum stays the same, the waveform does not">Phases
            <select class="phases">
              ${Object.entries(PHASES).map(([id, name]) => `<option value="${id}">${name}</option>`).join("")}
            </select></label>
          <label class="field" title="The seed of the random phases">Seed <input type="number" class="seed" min="0" step="1"></label>
          <button type="button" class="reorder" title="Draw a random seed: other random phases">New draw</button>
        </fieldset>
        <p class="hint">Pull the first three bars to the bottom and the pitch stays where it was. Change the phases and the spectrum stays, but the waveform and the sound change; this tab plays at one loudness whatever the phases. Space plays.</p>
      </aside>
    </div>`;
  const query = (selector) => root.querySelector(selector);
  const ui = {
    f0: query(".f0"), count: query(".count"), shape: query(".shape"), phases: query(".phases"), seed: query(".seed"), reorder: query(".reorder"),
    bars: query("canvas.bars"), periods: query("canvas.periods"), result: query("canvas.result-stft"),
  };
  // the slider is on a log axis; its box shows Hz
  const f0Box = numberBox(ui.f0, { toBox: Math.exp, fromBox: Math.log, digits: 1 });
  ui.f0.previousElementSibling.before(f0Box.box);

  function showSettings() {
    ui.f0.value = Math.log(state.f0);
    f0Box.show();
    ui.count.value = state.levels_db.length;
    ui.phases.value = state.phases;
    ui.seed.value = state.seed;
    ui.seed.disabled = ui.reorder.disabled = state.phases !== "random";
  }

  ui.f0.addEventListener("input", () => {
    if (!state) return;
    renderBars(Math.exp(Number(ui.f0.value)));
  });
  ui.f0.addEventListener("change", () => {
    const next = withF0(state, Math.exp(Number(ui.f0.value)));
    if (next.f0 !== state.f0) commit(next);
  });
  ui.count.addEventListener("change", () => {
    const count = Math.round(typedNumber(ui.count.value, NaN));
    if (count >= 1 && count <= MAX_HARMONICS && count !== state.levels_db.length) commit(withCount(state, count));
    else ui.count.value = state.levels_db.length;
  });
  ui.shape.addEventListener("change", () => {
    const shape = ui.shape.value;
    ui.shape.value = ""; // so the same shape can be chosen again
    if (shape) commit(withShape(state, shape));
  });
  ui.phases.addEventListener("change", () => commit({ ...state, phases: ui.phases.value }));
  ui.seed.addEventListener("change", () => {
    const seed = Math.round(typedNumber(ui.seed.value, NaN));
    if (Number.isInteger(seed) && seed >= 0 && seed !== state.seed) commit({ ...state, seed });
    else ui.seed.value = state.seed;
  });
  ui.reorder.addEventListener("click", () => commit({ ...state, seed: randomSeed(state.seed) }, { play: true }));

  // --- the bars ------------------------------------------------------------------------

  const style = (name, fallback) => getComputedStyle(ui.bars).getPropertyValue(name).trim() || fallback;

  function barsPlot(count) {
    const width = ui.bars.clientWidth || 600;
    const height = ui.bars.clientHeight || 240;
    const [x0, x1, y0, y1] = [BARS_MARGIN.left, width - BARS_MARGIN.right, BARS_MARGIN.top, height - BARS_MARGIN.bottom];
    const axisBottom = y1 - OFF_STRIP; // FLOOR_DB; the off strip is under it
    const slot = (x1 - x0) / count;
    return {
      width, height, x0, x1, y0, y1, axisBottom, slot,
      x: (index) => x0 + (index + 0.5) * slot, // a bar's center
      y: (db) => y0 + (db / FLOOR_DB) * (axisBottom - y0),
      at: ([px, py]) => [Math.min(count - 1, Math.max(0, (px - x0) / slot - 0.5)), py > axisBottom ? -Infinity : ((py - y0) / (axisBottom - y0)) * FLOOR_DB],
    };
  }

  function renderBars(f0 = state?.f0) {
    const canvas = ui.bars;
    const context = fitCanvasInCssPixels(canvas);
    context.clearRect(0, 0, canvas.clientWidth || 600, canvas.clientHeight || 240);
    if (!state) return;
    const levels = edited ?? state.levels_db;
    const plot = barsPlot(levels.length);
    drawBorder(context, canvas, plot);
    drawValueTicks(context, { ...plot, y1: plot.axisBottom }, LEVEL_TICKS, plot.y, (db) => `${db}`, { gridColor: style("--grid", "#eeece6") });
    context.textAlign = "right";
    context.textBaseline = "middle";
    context.fillText("off", plot.x0 - 6, plot.axisBottom + OFF_STRIP / 2);
    drawAxisName(context, plot, "dB");
    const heard = heardCount(f0, levels.length, state.fs);
    // harmonic numbers under the bars, as many as fit
    const every = [1, 2, 5, 10].find((step) => plot.slot * step >= 18) ?? 10;
    context.textAlign = "center";
    context.textBaseline = "top";
    levels.forEach((_, k) => {
      if ((k + 1) % every === 0 || k === 0) context.fillText(`${k + 1}`, plot.x(k), plot.y1 + 4);
    });
    context.fillText("harmonic number", (plot.x0 + plot.x1) / 2, plot.y1 + 18);
    const accent = style("--accent", "#2563eb");
    const muted = style("--muted", "#6b7280");
    const barWidth = Math.max(1, Math.min(18, plot.slot * 0.7));
    levels.forEach((level, k) => {
      if (level === null) return;
      context.fillStyle = k < heard ? accent : muted;
      context.globalAlpha = k < heard ? 1 : 0.35;
      const top = plot.y(level);
      context.fillRect(plot.x(k) - barWidth / 2, top, barWidth, plot.axisBottom - top);
    });
    context.globalAlpha = 1;
    // what the bar under the pointer is
    context.textAlign = "left";
    context.textBaseline = "bottom";
    context.fillStyle = style("--ink", "#1d232b");
    const k = hover === null ? null : Math.round(hover);
    const line =
      k !== null && k < levels.length
        ? `Harmonic ${k + 1}: ${Math.round((k + 1) * f0)} Hz, ${levels[k] === null ? "off" : `${levels[k]} dB`}${k < heard ? "" : " (above 8 kHz: not heard)"}`
        : `F0 ${f0.toFixed(1)} Hz, ${heard} of ${levels.length} harmonics heard (up to ${Math.round(heard * f0)} Hz)`;
    context.fillText(line, plot.x0, plot.y0 - 6);
  }

  const onBars = (event) => barsPlot(state.levels_db.length).at(pointerPosition(ui.bars, event));
  ui.bars.addEventListener("pointerdown", (event) => {
    if (!state || event.button !== 0) return;
    event.preventDefault();
    ui.bars.setPointerCapture(event.pointerId);
    const [x, y] = onBars(event);
    edited = [...state.levels_db];
    edited[Math.round(x)] = levelFrom(y);
    last = [x, y];
    renderBars();
  });
  ui.bars.addEventListener("pointermove", (event) => {
    if (!state) return;
    const moves = event.getCoalescedEvents?.() ?? [];
    for (const move of moves.length ? moves : [event]) {
      const next = onBars(move);
      hover = next[0];
      if (!edited) continue;
      // a stroke into the off strip switches bars off; the line's slope is drawn from the axis's floor
      const toLevel = ([x, y]) => [x, Number.isFinite(y) ? y : FLOOR_DB - 1];
      edited = drawOnBars(edited, toLevel(last), toLevel(next));
      last = next;
    }
    renderBars();
  });
  ui.bars.addEventListener("pointerleave", () => {
    hover = null;
    if (!edited) renderBars();
  });
  const finish = (event) => {
    if (!edited) return;
    const levels = edited;
    edited = last = null;
    if (event.type === "pointercancel") return renderBars();
    commit({ ...state, levels_db: levels });
  };
  ui.bars.addEventListener("pointerup", finish);
  ui.bars.addEventListener("pointercancel", finish);

  // --- three periods of the waveform ----------------------------------------------------

  function renderPeriods() {
    const canvas = ui.periods;
    const context = fitCanvasInCssPixels(canvas);
    const width = canvas.clientWidth || 600;
    const height = canvas.clientHeight || 120;
    context.clearRect(0, 0, width, height);
    if (!state) return;
    const plot = { x0: WAVE_MARGIN.left, x1: width - WAVE_MARGIN.right, y0: WAVE_MARGIN.top, y1: height - WAVE_MARGIN.bottom };
    drawBorder(context, canvas, plot);
    context.textAlign = "left";
    context.textBaseline = "bottom";
    context.fillStyle = style("--ink", "#1d232b");
    const rmsDb = sound?.playbackRmsDb;
    if (!sound || !Number.isFinite(rmsDb)) {
      context.fillText("Three periods of the result: Play to make it", plot.x0, plot.y0 - 6);
      return;
    }
    // the samples are at RMS 1 and play at rmsDb: full scale is this many of them
    const fullScale = 10 ** (-rmsDb / 20);
    const middle = (plot.y0 + plot.y1) / 2;
    const y = (value) => middle - (value / fullScale) * ((plot.y1 - plot.y0) / 2);
    context.strokeStyle = style("--muted", "#6b7280");
    context.setLineDash([3, 3]);
    for (const edge of [1, -1]) {
      context.beginPath();
      context.moveTo(plot.x0, y(edge * fullScale));
      context.lineTo(plot.x1, y(edge * fullScale));
      context.stroke();
    }
    context.setLineDash([]);
    const { samples, fs } = sound;
    const length = Math.min(samples.length, Math.round((PERIODS * fs) / state.f0));
    const start = Math.max(0, Math.floor((samples.length - length) / 2));
    let peak = 0;
    context.strokeStyle = style("--accent", "#2563eb");
    context.beginPath();
    for (let i = 0; i < length; i++) {
      const value = samples[start + i];
      peak = Math.max(peak, Math.abs(value));
      const x = plot.x0 + (i / Math.max(1, length - 1)) * (plot.x1 - plot.x0);
      if (i) context.lineTo(x, y(value));
      else context.moveTo(x, y(value));
    }
    context.stroke();
    const peakDb = rmsDb + 20 * Math.log10(Math.max(peak, 1e-12));
    context.fillText(`Three periods, as played: peak ${peakDb.toFixed(1)} dBFS, RMS ${rmsDb.toFixed(1)} dBFS`, plot.x0, plot.y0 - 6);
  }

  // --- the result's spectrogram ---------------------------------------------------------

  const resultPanel = logSpectrogramPlot(ui.result, MARGIN);

  function renderResult() {
    const context = resultPanel.clear();
    if (!state) return;
    const plot = resultPanel.geometry(F_LO, F_HI, sound ? soundSeconds(sound) : state.duration);
    resultPanel.draw(context, plot, sound?.spectrogram, { named: true });
    if (playhead !== null) drawPlayhead(context, plot, plot.x(playhead), "#ffffff");
    drawTitle(context, plot, sound ? "The result" : "The result: Play to make it");
  }

  new ResizeObserver(() => renderBars()).observe(ui.bars);
  new ResizeObserver(renderPeriods).observe(ui.periods);
  new ResizeObserver(renderResult).observe(ui.result);

  return {
    id: "draw_harmonics",
    figure: root.querySelector(".result-box .panel-stack"), // where the shell shows synthesis progress
    setDocument(next) {
      edited = last = null;
      state = next;
      showSettings();
      renderBars();
      renderPeriods();
      renderResult();
    },
    setResult(next) {
      sound = next ?? null;
      renderPeriods();
      renderResult();
    },
    setPlayhead(t) {
      playhead = t;
      renderResult();
    },
    key() {
      return false;
    },
  };
}
