// Places every timeline shot on the desk as a physical object.
// Objects follow a gently wandering path from left to right, staggered up and down,
// so the camera always travels a short, natural distance to the next one.
import { random } from "remotion";
import type { Scene } from "../Main";

export type WObj = {
  scene: Scene; kind: "print" | "film" | "sheet" | "card";
  x: number; y: number; w: number; h: number; rot: number;
  iw: number; ih: number; border: number; borderY: number; labelH: number;
};

export const LABEL_H = 300;

const size = (s: Scene): Omit<WObj, "x" | "y" | "rot" | "scene"> => {
  if (s.type === "foot") {
    const a = Math.min(1.9, Math.max(1.2, s.aspect || 1.33));
    const iw = 1500, ih = iw / a;
    return { kind: "film", iw, ih, border: 30, borderY: 95, w: iw + 60, h: ih + 190, labelH: 0 };
  }
  if (s.type === "photo" || s.type === "spot") {
    const a = s.aspect || 1.33;
    let iw: number, ih: number;
    if (a >= 1) { iw = 1500; ih = iw / a; if (ih > 1150) { ih = 1150; iw = ih * a; } }
    else { ih = 1250; iw = ih * a; }
    const b = 34;
    const cap = s.type === "spot" ? (s.params.name || s.params.cap) : s.params.cap;
    return { kind: "print", iw, ih, border: b, borderY: b, w: iw + 2 * b, h: ih + 2 * b, labelH: cap ? LABEL_H : 0 };
  }
  if (s.type === "card") {
    const iw = 1560, ih = 960;
    return { kind: "card", iw, ih, border: 0, borderY: 0, w: iw, h: ih, labelH: 0 };
  }
  const iw = 1700, ih = iw * 1080 / 1920, b = 40;
  return { kind: "sheet", iw, ih, border: b, borderY: b, w: iw + 2 * b, h: ih + 2 * b, labelH: 0 };
};

export const layoutWorld = (scenes: Scene[]): WObj[] => {
  const out: WObj[] = [];
  const seen = new Set<string>(); // a caption is shown only the first time
  let x = 0, y = 0, heading = 0;
  scenes.forEach((s0, i) => {
    let s = s0;
    const cap = String(s.type === "spot" ? (s.params.name || s.params.cap || "") : (s.params.cap || ""));
    if (cap && seen.has(cap)) s = { ...s, params: { ...s.params, cap: "", name: "", sub: "", orig: "" } };
    else if (cap) seen.add(cap);
    const d = size(s);
    const rotMax = d.kind === "print" || d.kind === "card" ? 3.6 : d.kind === "film" ? 1.4 : 1.1;
    const rot = (random(`rot${i}`) - 0.5) * 2 * rotMax;
    if (i > 0) {
      const p = out[i - 1];
      heading = Math.max(-0.55, Math.min(0.55, heading + (random(`hd${i}`) - 0.5) * 0.7));
      const gap = 200 + random(`gap${i}`) * 180;
      const step = (p.w + d.w) / 2 + gap;
      // stagger: alternate above / below the path
      const stagger = (i % 2 === 0 ? 1 : -1) * (120 + random(`st${i}`) * 220);
      x = p.x + step * Math.cos(heading);
      y = p.y + step * Math.sin(heading) * 0.6 + stagger - (out[i - 2] ? 0 : 0);
      // keep the path from wandering too far up or down the desk
      y = y * 0.85;
    }
    out.push({ scene: s, x, y, rot, ...d });
  });
  return out;
};
