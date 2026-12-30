"""The Draw path tab's state, and the sound it describes.

A path is a stroke drawn on a top view of the listener, and an elevation
track along the same path (docs/design/tabs/draw_path.md)::

    {"draw_path": 1, "sonore": "0.11.0", "duration": 3.0, "fs": 16000,
     "source": "noise", "room": "dry",
     "stroke": [[t, x, y], ...], "elevation_along": 0 or [fractions, degrees],
     "speed": null or [fractions, speeds], "smoothing": 0.15}

``stroke`` holds the pointer's positions as drawn: ``t`` in seconds from
the start of the stroke, ``x`` to the listener's right and ``y`` ahead, in
meters. The stroke keeps its own timing, stretched to the page's duration
(W6), so how fast you drew each part is how fast the sound moves there. Its
points are first put every 10 ms and smoothed with a 30 ms Gaussian (W3),
which takes out the speed changes the pointer's events add at every screen
frame; ``tools/measure_draw_path.py`` measured both. A speed track, when
drawn, replaces the drawing's timing: relative speeds at fractions of the
path's length from its start (W7), scaled so the trip takes the duration,
none slower than 1/20 of the fastest (W8). The top view gives each
point its direction around the listener and its distance; the elevation
track lifts it on the sphere of that distance, from -40 to 90 degrees, the
measured range. The elevation track is laid out along the path, at
fractions of its length as the speed track is, so that editing the speed
does not move where on the path the elevation changes (issue #152;
draw_path.md, W10 to W12). States saved before 2026-12-30 hold
``"elevation"`` over the page's time instead, which :func:`upgrade`
converts.

The sound is rendered at 32 kHz whatever the page's rate (W5), since the
cues that change most with elevation lie above the 8 kHz the page's 16 kHz
reaches, through the MIT KEMAR HRIRs (W2) with the travel time from their
1.4 m put back (W4). It has two channels, one per ear, for headphones.
"""

from __future__ import annotations

import functools
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import sonore as so
from scipy.ndimage import gaussian_filter1d

from . import sources
from .shared import number

FORMAT = 1
MAX_DURATION = 30.0  # seconds, the whole app's limit (docs/design/app.md, D10)
FS = 32000  # the tab's own rate (draw_path.md, W5)
SOURCES = ("noise", "syllables", "draw_speech", "file")
ROOMS = ("dry", "room")
ROOM_RT60 = 0.6  # s, a living room's (an estimate, as in sonore's moving-sound gallery)
HALF_WIDTH = 4.0  # m: the top view spans -4..4 m on both axes
MIN_DISTANCE = 0.25  # m from the head's center; a path is kept at least this far out
ELEVATION_RANGE = (-40.0, 90.0)  # degrees, the measured range
MAX_POINTS = 20000  # a stroke of 30 s at 120 events a second is 3600
SLOWEST = 1 / 20  # of the speed track's fastest (draw_path.md, W8)
STEP = 0.01  # s, the spacing the stroke is put on before smoothing (draw_path.md, W3)
SMOOTHING = 0.03  # s, the Gaussian's standard deviation (draw_path.md, W3)
SHAPE_SMOOTHING = 0.15  # m, the default width of a second Gaussian along the path, for the hand's wobble
MAX_SHAPE_SMOOTHING = 0.5  # m, the widest the page offers
SHAPE_STEP = 0.01  # m, the spacing the path is put on for it
ELEVATION_TOLERANCE = 1.5  # degrees, how far a simplified elevation track may stray (the page's, app/draw_path/tab.js)
FRACTION_DIGITS = 4  # decimals a fraction of the path is saved with, as the page saves breakpoint times
STEP_WIDTH = 1e-4  # of the path: how wide a step is where an old track changed during a pause
HRIR_FILE = Path(__file__).resolve().parent / "data" / "mit_kemar.npz"


def check(state: Mapping[str, Any]) -> None:
    """Raise ``ValueError`` saying what is wrong with ``state``, if anything."""
    if state.get("draw_path") != FORMAT:
        raise ValueError(f"not a Draw path state of format {FORMAT}: 'draw_path' is {state.get('draw_path')!r}")
    duration = state.get("duration")
    if not number(duration) or not 0 < duration <= MAX_DURATION:
        raise ValueError(f"'duration' must be a number of seconds in (0, {MAX_DURATION:g}], not {duration!r}")
    if state.get("source", "noise") not in SOURCES:
        raise ValueError(f"'source' must be one of {SOURCES}, not {state.get('source')!r}")
    if state.get("room", "dry") not in ROOMS:
        raise ValueError(f"'room' must be one of {ROOMS}, not {state.get('room')!r}")
    stroke = state.get("stroke", [])
    if not isinstance(stroke, list) or len(stroke) > MAX_POINTS:
        raise ValueError(f"'stroke' must be a list of at most {MAX_POINTS} [t, x, y] points")
    for point in stroke:
        if not (isinstance(point, list) and len(point) == 3 and all(number(value) for value in point)):
            raise ValueError(f"each point of 'stroke' must be [t, x, y], numbers, not {point!r}")
    if any(later[0] < earlier[0] for earlier, later in zip(stroke, stroke[1:])):
        raise ValueError("the stroke's times must not go back")
    shape = state.get("smoothing", SHAPE_SMOOTHING)
    if not number(shape) or not 0 <= shape <= MAX_SHAPE_SMOOTHING:
        raise ValueError(f"'smoothing' must be a width in meters from 0 to {MAX_SHAPE_SMOOTHING:g}, not {shape!r}")
    speed = state.get("speed")
    if speed is not None:
        valid = (
            isinstance(speed, list) and len(speed) == 2 and all(isinstance(part, list) for part in speed)
            and len(speed[0]) == len(speed[1]) > 0 and all(number(value) for part in speed for value in part)
            and all(0 <= fraction <= 1 for fraction in speed[0]) and all(value > 0 for value in speed[1])
        )
        if not valid:
            raise ValueError("'speed' must be null or [fractions, speeds]: fractions of the path from 0 to 1, speeds above 0")
    if "elevation" in state:  # saved before 2026-12-30, over the page's time
        if not (number(state["elevation"]) or _is_track(state["elevation"])):
            raise ValueError("'elevation' must be a number of degrees or [times, degrees]")
    along = state.get("elevation_along", 0)
    if not (number(along) or (_is_track(along) and all(0 <= fraction <= 1 for fraction in along[0]))):
        raise ValueError("'elevation_along' must be a number of degrees or [fractions, degrees]: fractions of the path from 0 to 1")


def _is_track(value: Any) -> bool:
    """Whether ``value`` is ``[xs, values]``: two lists of numbers of one length, not empty."""
    return (
        isinstance(value, list) and len(value) == 2 and all(isinstance(part, list) for part in value)
        and len(value[0]) == len(value[1]) > 0 and all(number(item) for part in value for item in part)
    )


def smoothed(stroke: list[list[float]], shape: float = SHAPE_SMOOTHING) -> tuple[np.ndarray, np.ndarray]:
    """The stroke put every ``STEP`` seconds and smoothed with a Gaussian of
    ``SMOOTHING`` seconds (W3), which takes out the pointer's steps, then its
    shape smoothed along the path with a Gaussian ``shape`` meters wide
    (``SHAPE_SMOOTHING`` unless the state says), which takes out the hand's wobble and leaves each point's time:
    its times from 0 and its (x, y) points."""
    drawn = np.asarray(stroke, dtype=float)
    times = drawn[:, 0] - drawn[0, 0]
    if times[-1] <= 0:
        return np.array([0.0]), drawn[-1:, 1:]
    # where the pointer reported two positions at one time, the later one stands
    keep = np.append(np.diff(times) > 0, True)
    times, points = times[keep], drawn[keep, 1:]
    grid = np.arange(0.0, times[-1] + STEP / 2, STEP)
    resampled = np.column_stack([np.interp(grid, times, points[:, k]) for k in range(2)])
    return grid, smooth_shape(gaussian_filter1d(resampled, SMOOTHING / STEP, axis=0, mode="nearest"), shape)


def smooth_shape(points: np.ndarray, width: float) -> np.ndarray:
    """``points`` moved to a Gaussian average of the path around them,
    ``width`` meters wide along it, each at the same distance along the
    path as before."""
    along = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    if not (along[-1] > 0 and width > 0):
        return points
    # evenly spaced from end to end, at most SHAPE_STEP apart
    grid = np.linspace(0.0, along[-1], int(np.ceil(along[-1] / SHAPE_STEP)) + 1)
    spacing = grid[1] - grid[0]
    even = np.column_stack([np.interp(grid, along, points[:, k]) for k in range(2)])
    # mirrored through each end point, so a straight end stays where it was drawn
    pad = min(len(even) - 1, int(4 * width / spacing + 0.5))
    padded = np.concatenate([2 * even[0] - even[pad:0:-1], even, 2 * even[-1] - even[-2 : -2 - pad : -1]])
    shape = gaussian_filter1d(padded, width / spacing, axis=0, mode="nearest")[pad : pad + len(even)]
    return np.column_stack([np.interp(along, grid, shape[:, k]) for k in range(2)])


def speed_times(state: Mapping[str, Any], points: np.ndarray) -> np.ndarray | None:
    """Times from 0 to 1 at which the path passes ``points`` (the smoothed
    stroke) under the speed track, or None when there is no track or no
    distance to cover. Speeds are interpolated on a log scale, as the track
    shows them, and kept at least ``SLOWEST`` of the fastest (W8)."""
    speed = state.get("speed")
    steps = np.hypot(*np.diff(points, axis=0).T)
    if speed is None or not steps.sum() > 0:
        return None
    along = np.concatenate([[0.0], np.cumsum(steps)]) / steps.sum()
    fractions, speeds = np.asarray(speed[0], dtype=float), np.log2(np.asarray(speed[1], dtype=float))
    order = np.argsort(fractions, kind="stable")
    middles = (along[:-1] + along[1:]) / 2
    relative = 2 ** np.interp(middles, fractions[order], speeds[order])
    relative = np.maximum(relative, SLOWEST * 2 ** speeds.max())
    times = np.concatenate([[0.0], np.cumsum(steps / relative)])
    return times / times[-1]


def elevation_at(track: Any, x: np.ndarray) -> np.ndarray:
    """An elevation ``track`` (a number of degrees, or ``[xs, degrees]``) at
    ``x``, linear between breakpoints and held beyond them, kept within the
    measured range. ``x`` is fractions of the path for ``"elevation_along"``,
    and page times for the old ``"elevation"``."""
    if number(track):
        values = np.full(len(x), float(track))
    else:
        values = np.interp(x, np.asarray(track[0], dtype=float), np.asarray(track[1], dtype=float))
    return np.clip(values, *ELEVATION_RANGE)


def fractions_along(flat: np.ndarray) -> np.ndarray | None:
    """Each point's distance along the path ``flat`` from its start, as a
    fraction of the path's length; None for a path of length 0 (one point,
    or points all at one place)."""
    steps = np.hypot(*np.diff(flat, axis=0).T) if len(flat) > 1 else np.zeros(0)
    if not steps.sum() > 0:
        return None
    return np.concatenate([[0.0], np.cumsum(steps)]) / steps.sum()


def simplify(points: list[list[float]], tolerance: float) -> list[list[float]]:
    """Ramer-Douglas-Peucker on ``[[x, value], ...]`` sorted by x: every
    point more than ``tolerance`` from the chord between the kept points on
    either side is kept. It does what the page's ``simplify``
    (app/draw_speech/model.js) does, so that a track converted here and on
    the page comes out the same."""
    if len(points) <= 2:
        return list(points)
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        (first_x, first_value), (last_x, last_value) = points[first], points[last]
        worst, deviation = -1, tolerance
        for index in range(first + 1, last):
            x, value = points[index]
            chord = first_value if last_x == first_x else first_value + (last_value - first_value) * (x - first_x) / (last_x - first_x)
            if abs(value - chord) > deviation:
                worst, deviation = index, abs(value - chord)
        if worst >= 0:
            keep[worst] = True
            stack += [(first, worst), (worst, last)]
    return [point for point, kept in zip(points, keep, strict=True) if kept]


def upgrade(state: Mapping[str, Any]) -> dict[str, Any]:
    """``state`` with an elevation track over the page's time, as saved
    before 2026-12-30, laid along the path instead (draw_path.md, W11).

    The sound reads the elevation only at the smoothed path's points, so the
    old track is read at each of them and put at that point's fraction of
    the path, then simplified as a drawn elevation stroke is, to within
    ``ELEVATION_TOLERANCE``. Two cases cannot be kept. Where the drawing
    pauses (``"speed": null``), the sound stands still while time passes,
    and an elevation that changed during the pause becomes a step
    ``STEP_WIDTH`` of the path wide. A path of length 0 takes the old
    track's first value. The page's ``upgradeSection``
    (app/draw_path/model.js) does the same."""
    if "elevation" not in state:
        return dict(state)
    upgraded = {key: value for key, value in state.items() if key != "elevation"}
    old = state["elevation"]
    if number(old):
        upgraded["elevation_along"] = old
        return upgraded
    first = round(float(elevation_at(old, np.zeros(1))[0]), 2)
    if not state.get("stroke"):
        upgraded["elevation_along"] = first
        return upgraded
    times, flat = path_in_time(upgraded)
    along = fractions_along(flat)
    if along is None:
        upgraded["elevation_along"] = first
        return upgraded
    values = elevation_at(old, times).tolist()
    points: list[list[float]] = []
    index = 0
    while index < len(values):
        # a run of points at one place: the value on reaching it, and after it
        end = index
        while end + 1 < len(values) and along[end + 1] == along[index]:
            end += 1
        fraction = float(along[index])
        if not points or fraction > points[-1][0]:
            points.append([fraction, values[index]])
            if values[end] != values[index]:
                points.append([fraction + STEP_WIDTH, values[end]])
        index = end + 1
    track = simplify([[min(1.0, fraction), value] for fraction, value in points], ELEVATION_TOLERANCE)
    tidy: list[list[float]] = []
    for fraction, value in track:
        rounded = [round(fraction, FRACTION_DIGITS), round(value, 2)]
        if tidy and tidy[-1][0] == rounded[0]:
            tidy[-1] = rounded
        else:
            tidy.append(rounded)
    if all(value == tidy[0][1] for _, value in tidy):
        upgraded["elevation_along"] = tidy[0][1]
    else:
        upgraded["elevation_along"] = [[fraction for fraction, _ in tidy], [value for _, value in tidy]]
    return upgraded


def path_in_time(state: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """``(times, flat)``: the smoothed stroke's points on the top view, in
    meters, and the page times at which the sound passes them."""
    duration = float(state["duration"])
    stroke_times, flat = smoothed(state["stroke"], float(state.get("smoothing", SHAPE_SMOOTHING)))
    along = speed_times(state, flat)
    if along is not None:
        # points the pointer reported at one place take no time; keep the first
        keep = np.append(True, np.diff(along) > 0)
        times, flat = along[keep] * duration, flat[keep]
    elif stroke_times[-1] > 0:
        times = stroke_times / stroke_times[-1] * duration
    else:
        times = np.array([0.0, duration])
    if len(flat) < len(times):
        flat = np.repeat(flat, len(times), axis=0)
    return times, flat


def trajectory(state: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """``(times, points)`` for ``so.move_sound``: the smoothed stroke stretched
    to the page's duration, each point at its drawn direction and distance
    (at least ``MIN_DISTANCE``), lifted to the elevation track's angle at its
    fraction of the path; Cartesian, meters, x right, y ahead, z up."""
    state = upgrade(state)
    times, flat = path_in_time(state)
    along = fractions_along(flat)
    elevation = elevation_at(state.get("elevation_along", 0), np.zeros(len(flat)) if along is None else along)
    distance = np.maximum(np.hypot(flat[:, 0], flat[:, 1]), MIN_DISTANCE)
    azimuth = np.degrees(np.arctan2(flat[:, 0], flat[:, 1]))
    points = np.column_stack(so.hcc_to_rect(100 * distance, elevation, azimuth))
    return times, points


@functools.cache
def hrirs() -> so.HRIRSet:
    """MIT KEMAR (draw_path.md, W2), with the 1.4 m travel time its files leave out put back
    in front of every IR (W4), so paths nearer than 1.4 m render."""
    with np.load(HRIR_FILE) as data:
        irs, positions, fs = data["irs"].astype(float), data["positions"].astype(float), float(data["fs"])
    radius = float(np.median(np.linalg.norm(positions, axis=1)))
    travel = int(round(radius / so.SPEED_OF_SOUND * fs))
    return so.HRIRSet(np.pad(irs, ((0, 0), (0, 0), (travel, 0))), positions, fs)


def source(state: Mapping[str, Any]) -> so.Sound:
    """The sound that moves, at the tab's rate, RMS 1."""
    if state.get("source", "noise") == "noise":
        noise = so.gaussian_noise(float(state["duration"]), FS, rng=int(state.get("seed", 1)))
        return noise / noise.rms
    sound = sources.source({**state, "fs": FS}, silent="there is nothing to move")
    return sound / sound.rms


def synthesize(state: Mapping[str, Any]) -> so.Sound:
    """The sound ``state`` describes: its source moved along the path by
    ``so.move_sound``, two channels at 32 kHz."""
    check(state)
    if not state.get("stroke"):
        raise ValueError("no path drawn yet: draw one on the top view to hear it")
    room = None
    if state.get("room", "dry") == "room":
        room = so.synth_ir(ROOM_RT60, FS, n_channels=2, rng=int(state.get("seed", 1)))
    try:
        return so.move_sound(source(state), trajectory(state), hrirs(), room=room)
    except ValueError as error:
        if "faster" in str(error):
            raise ValueError("this path moves faster than sound somewhere: draw it more slowly or lengthen the duration") from None
        raise
