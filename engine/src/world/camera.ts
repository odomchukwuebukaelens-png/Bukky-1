// The camera: framing for each object, and the continuous path between them.
import type { WObj } from "./layout";

export const W = 1920, H = 1080;
export type Cam = { x: number; y: number; s: number; r: number; hx: number; hy: number; idx: number };

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const easeIO = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const smooth = (a: number, b: number, v: number) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const rotv = (x: number, y: number, deg: number) => {
  const a = (deg * Math.PI) / 180; return [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
};

type F = { x: number; y: number; s: number; r: number };

/** Where the camera looks while holding on object o at time t. */
export const framing = (o: WObj, i: number, t: number): F => {
  const sc = o.scene;
  const u = clamp01((t - sc.start) / Math.max(0.5, sc.dur));
  const eu = smooth(0, 1, u);
  const dir = i % 2 === 0 ? 1 : -1;
  if (o.kind === "film" || o.kind === "sheet") {
    const base = Math.max(W / o.iw, H / o.ih) * 1.035;
    let push = o.kind === "film" ? 1 + 0.045 * eu : 1 + 0.015 * eu;
    let ox = 0, oy = 0;
    if (o.kind === "film" && sc.dur > 7) {
      // long take: a second, slower move tightens on the upper middle of the frame
      const k = smooth(sc.dur * 0.45, sc.dur * 0.45 + 2.2, t - sc.start);
      push *= 1 + 0.16 * k;
      [ox, oy] = rotv(dir * 0.06 * o.iw * k, -0.07 * o.ih * k, o.rot);
    }
    return { x: o.x + ox, y: o.y + oy, s: base * push, r: o.rot };
  }
  if (o.kind === "card") {
    const s = Math.min((0.8 * H) / o.h, (0.8 * W) / o.w);
    return { x: o.x, y: o.y, s: s * (1 + 0.06 * eu), r: o.rot * 0.85 };
  }
  // print
  const boxH = o.h + o.labelH, boxW = o.w;
  let s = Math.min((0.9 * H) / boxH, (0.86 * W) / boxW);
  let [cx, cy] = rotv(0, o.labelH / 2, o.rot);
  cx += o.x; cy += o.y;
  const aspect = o.iw / o.ih;
  if (sc.type === "spot") {
    const fx = Number(sc.params.fx || 50) / 100 - 0.5, fy = Number(sc.params.fy || 33) / 100 - 0.5;
    const [ox, oy] = rotv(fx * o.iw, fy * o.ih, o.rot);
    const k = smooth(1.1, 2.5, t - sc.start); // push in on the face
    const sFace = s * 1.6;
    return { x: cx + (o.x + ox - cx) * k, y: cy + (o.y + oy - cy) * k, s: s * Math.pow(sFace / s, k) * (1 + 0.04 * eu), r: o.rot * 0.6 };
  }
  if (aspect > 1.55 && !o.labelH) {
    // wide print: fill the height and explore it from one side to the other
    s = (0.94 * H) / o.h;
    const span = Math.max(0, (o.w * s - W * 0.92) / 2 / s);
    const [px, py] = rotv(dir * span * (eu * 2 - 1), 0, o.rot);
    return { x: o.x + px, y: o.y + py, s: s * (1 + 0.03 * eu), r: o.rot };
  }
  const [dx, dy] = rotv(dir * ((0.03 * W) / s) * (eu - 0.5), ((0.012 * H) / s) * (eu - 0.5), o.rot);
  if (sc.dur > 7) {
    // long hold: explore a detail (faces sit in the upper part of most prints), then stay there
    const k = smooth(sc.dur * 0.42, sc.dur * 0.42 + 2.0, t - sc.start);
    const fx = Number(sc.params.fx || 50) / 100 - 0.5, fy = Number(sc.params.fy || 36) / 100 - 0.5;
    const [px, py] = rotv(fx * o.iw, fy * o.ih, o.rot);
    const s2 = s * 1.75;
    return { x: cx + dx + (o.x + px - cx - dx) * k, y: cy + dy + (o.y + py - cy - dy) * k, s: s * Math.pow(s2 / s, k) * (1 + 0.05 * eu), r: o.rot * 0.6 };
  }
  return { x: cx + dx, y: cy + dy, s: s * (1 + 0.07 * eu), r: o.rot * 0.6 };
};

const win = (objs: WObj[], i: number) => {
  // transition window around the start of shot i
  const a = Math.min(0.5, 0.3 * objs[i - 1].scene.dur);
  const b = Math.min(0.8, 0.35 * objs[i].scene.dur);
  return [objs[i].scene.start - a, objs[i].scene.start + b];
};

const shotAt = (objs: WObj[], t: number) => {
  let lo = 0, hi = objs.length - 1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (objs[m].scene.start <= t) lo = m; else hi = m - 1; }
  return lo;
};

/** Returns [from, to, progress] when t is inside a transition, else null. */
const transition = (objs: WObj[], t: number): [number, number, number] | null => {
  const i = shotAt(objs, t);
  for (const j of [i, i + 1]) {
    if (j <= 0 || j >= objs.length) continue;
    const [a, b] = win(objs, j);
    if (t >= a && t < b) return [j - 1, j, easeIO((t - a) / (b - a))];
  }
  return null;
};

export const cameraAt = (objs: WObj[], t: number): Cam => {
  const hx = 3.0 * Math.sin(t * 0.83 + 0.4) + 1.5 * Math.sin(t * 2.11 + 1.3) + 0.6 * Math.sin(t * 4.7);
  const hy = 2.4 * Math.sin(t * 0.71 + 2.0) + 1.2 * Math.sin(t * 1.93);
  const hr = 0.11 * Math.sin(t * 0.53);
  if (!objs.length) return { x: 0, y: 0, s: 1, r: 0, hx, hy, idx: 0 };
  const tr = transition(objs, t);
  if (!tr) {
    const i = shotAt(objs, t);
    const f = framing(objs[i], i, t);
    return { ...f, r: f.r + hr, hx, hy, idx: i };
  }
  const [i0, i1, e] = tr;
  const [a, b] = win(objs, i1);
  const f0 = framing(objs[i0], i0, a), f1 = framing(objs[i1], i1, b);
  const dist = Math.hypot(f1.x - f0.x, f1.y - f0.y) * Math.min(f0.s, f1.s);
  const k = Math.min(0.34, 0.08 + (0.14 * dist) / W); // pull back a little on the way, like a real move
  const s = Math.exp(Math.log(f0.s) + (Math.log(f1.s) - Math.log(f0.s)) * e) * (1 - k * Math.sin(Math.PI * e));
  return {
    x: f0.x + (f1.x - f0.x) * e, y: f0.y + (f1.y - f0.y) * e, s,
    r: f0.r + (f1.r - f0.r) * e + hr, hx, hy, idx: e < 0.5 ? i0 : i1,
  };
};

/** 1 for the hero object, 0 for everything else, blended during moves. */
export const focusWeights = (objs: WObj[], t: number): Record<number, number> => {
  const tr = transition(objs, t);
  if (!tr) return { [shotAt(objs, t)]: 1 };
  const [i0, i1, e] = tr;
  return { [i0]: 1 - e, [i1]: e };
};
