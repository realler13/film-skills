// film.ts: the one file every layer takes its numbers from. Copy to src/vfx/film.ts and set the values marked EDIT.
//
// THE CLOCK. Every graphics number is a zero-based film frame at FPS; out points are exclusive.
// Composition frame N of the graphics-only composition is film frame N. Repeat this sentence in the
// "note" of every data file.
export const FPS = 30;                 // EDIT: the delivery frame rate
export const FILM_FRAMES = 300;        // EDIT: the film's length in frames (the base film's frame count)

// THE SPACE. Layers draw in plate pixels: the pixels of the picture every track and position was measured on.
// The canvas is the delivery size; PlateSpace scales one into the other, so type is drawn at delivery size.
export const PLATE_W = 1280;           // EDIT
export const PLATE_H = 720;            // EDIT
export const CANVAS_W = 1920;          // EDIT: the composition's size (same shape as the plate)
export const CANVAS_H = 1080;          // EDIT

// ZONES, in plate pixels. Declared once so that every layer and every checker agree. These are examples:
// a band along the foot, a strip along the top, and the safe area between them for words, marks and panels.
export const TOP_H = 60;               // EDIT, or delete
export const FOOT_H = 64;              // EDIT, or delete
export const SAFE = {left: 64, right: PLATE_W - 64, top: TOP_H + 15, bottom: PLATE_H - FOOT_H - 20} as const;

// The film range the graphics may use, for example from the end of an opener to the start of the end title.
export const VFX_IN = 0;               // EDIT
export const VFX_OUT = FILM_FRAMES;    // EDIT

// Seconds to a film frame: ceil, not round. A caption starting at s first shows on frame ceil(FPS x s) + offset
// (offset: the film frame at which that clock's zero falls). The small epsilon keeps 0.1 x 30 = 3.0000000000000004
// from landing on frame 4.
export const frameAt = (seconds: number, offset = 0) => Math.ceil(seconds * FPS - 1e-6) + offset;

// Motion helpers: every animation is a pure function of the frame.
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
// Progress of frame f through [a, b], clamped.
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / Math.max(1e-6, b - a));
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const easeInOut = (t: number) => { const c = clamp01(t); return c * c * (3 - 2 * c); };
export const pad = (n: number, width: number) => String(Math.max(0, Math.round(n))).padStart(width, '0');
