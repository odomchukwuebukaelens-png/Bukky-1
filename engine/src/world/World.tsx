/*
 * Desk-world renderer: the whole video is one continuous camera journey over a
 * documentary desk. Every timeline shot becomes a physical object on the desk
 * (printed photo, film strip, paper sheet). A single camera function of time
 * travels between them with eased moves, holds with slow drift and handheld
 * sway, and is blurred in proportion to its speed.
 *
 * Modules:
 *   layout.ts  - places objects on the desk
 *   camera.ts  - framing per object and the camera path over time
 *   Objects    - how each kind of object is drawn (below)
 *   Overlays   - grain, lamp glow, vignette (below)
 */
import React from "react";
import {
  AbsoluteFill, Freeze, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import type { Scene, Timeline } from "../Main";
import { SceneView } from "../scenes/SceneView";
import { layoutWorld, WObj } from "./layout";
import { cameraAt, focusWeights, W, H } from "./camera";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const PHOTO_FILTER = "grayscale(1) contrast(1.1) sepia(0.14) brightness(0.96)";
const FILM_FILTER = "grayscale(1) contrast(1.12) brightness(0.97)";
const SHADOW = "22px 30px 48px rgba(0,0,0,0.62), 5px 8px 12px rgba(0,0,0,0.45)";

/* ---------- objects ---------- */

const Print: React.FC<{ o: WObj; local: number }> = ({ o, local }) => {
  const s = o.scene, p = s.params;
  const spot = s.type === "spot";
  const fx = Number(p.fx || 50), fy = Number(p.fy || 33);
  // spotlight closes in on the face once the camera has pushed in
  const r = spot ? interpolate(local, [1.4, 2.4], [95, 26], clamp) : 100;
  const dim = spot ? interpolate(local, [1.4, 2.4], [0, 0.72], clamp) : 0;
  return (
    <div style={{
      position: "absolute", left: -o.w / 2, top: -o.h / 2, width: o.w, height: o.h, padding: o.border, boxSizing: "border-box",
      backgroundImage: `linear-gradient(135deg, rgba(255,255,255,0.10), rgba(0,0,0,0.10)), url(${staticFile("world/paper.jpg")})`,
      backgroundSize: "cover", boxShadow: SHADOW,
    }}>
      <div style={{ position: "relative", width: "100%", height: "100%", overflow: "hidden", background: "#222" }}>
        {s.media ? <Img src={staticFile(s.media)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: PHOTO_FILTER }} /> : null}
        {spot ? <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at ${fx}% ${fy}%, rgba(0,0,0,0) ${r}%, rgba(0,0,0,${dim}) ${r + 10}%)` }} /> : null}
        {/* print sheen: light from the lamp at top-left */}
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(125deg, rgba(255,240,215,0.10) 0%, rgba(255,255,255,0) 40%, rgba(0,0,0,0.12) 100%)" }} />
      </div>
    </div>
  );
};

const Sprockets: React.FC<{ w: number; y: number; n: number }> = ({ w, y, n }) => (
  <>{[...Array(n)].map((_, i) => (
    <div key={i} style={{ position: "absolute", left: (i + 0.5) * (w / n) - 16, top: y, width: 32, height: 40, borderRadius: 6, background: "#2b241c" }} />
  ))}</>
);

const Film: React.FC<{ o: WObj; f: number; durF: number }> = ({ o, f, durF }) => {
  const s = o.scene;
  const fr = Math.max(0, Math.min(f, durF + 10)); // freeze before arrival and after leaving
  return (
    <div style={{ position: "absolute", left: -o.w / 2, top: -o.h / 2, width: o.w, height: o.h, background: "#0c0b0a", boxShadow: SHADOW }}>
      <Sprockets w={o.w} y={22} n={Math.round(o.w / 110)} />
      <Sprockets w={o.w} y={o.h - 62} n={Math.round(o.w / 110)} />
      <div style={{ position: "absolute", left: o.border, top: o.borderY, width: o.iw, height: o.ih, overflow: "hidden", background: "#111" }}>
        {s.media ? (
          <Freeze frame={fr}>
            <OffthreadVideo src={staticFile(s.media)} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: FILM_FILTER }} />
          </Freeze>
        ) : null}
      </div>
    </div>
  );
};

const Sheet: React.FC<{ o: WObj; f: number; durF: number }> = ({ o, f, durF }) => (
  // maps and any other designed scene, drawn on a paper sheet at 1920x1080
  <div style={{ position: "absolute", left: -o.w / 2, top: -o.h / 2, width: o.w, height: o.h, padding: o.border, boxSizing: "border-box",
    backgroundImage: `url(${staticFile("world/paper.jpg")})`, backgroundSize: "cover", boxShadow: SHADOW }}>
    <div style={{ position: "relative", width: 1920, height: 1080, overflow: "hidden", transform: `scale(${o.iw / 1920})`, transformOrigin: "0 0" }}>
      <Freeze frame={Math.max(0, Math.min(f, durF + 10))}>
        <SceneView scene={{ ...o.scene, params: { ...o.scene.params, cap: "", tag: "" } }} durF={durF} fs />
      </Freeze>
    </div>
  </div>
);

/* typographic hero: an index card with one name, date or phrase */
const Card: React.FC<{ o: WObj; local: number }> = ({ o, local }) => {
  const p = o.scene.params;
  const t = interpolate(local, [0.25, 0.85], [0, 1], clamp);
  const st = interpolate(local, [0.9, 1.4], [0, 1], clamp);
  const long = String(p.title || "").length > 18;
  return (
    <div style={{ position: "absolute", left: -o.w / 2, top: -o.h / 2, width: o.w, height: o.h, boxShadow: SHADOW,
      backgroundImage: `linear-gradient(135deg, rgba(255,255,255,0.08), rgba(0,0,0,0.10)), url(${staticFile("world/paper.jpg")})`, backgroundSize: "cover",
      display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: 90, boxSizing: "border-box" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, height: 4, background: "rgba(163,20,28,0.55)" }} />
      <div style={{ fontFamily: "PTSerif", fontWeight: 700, fontSize: long ? 128 : 168, lineHeight: 1.05, color: "#1b1915", textAlign: "center",
        opacity: t, letterSpacing: (1 - t) * 18 + 1, marginTop: 60 }}>{p.title}</div>
      {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 78, color: "#4a4136", marginTop: 34, textAlign: "center", opacity: st,
        transform: `translateY(${(1 - st) * 14}px)` }}>{p.sub}</div> : null}
    </div>
  );
};

/* caption printed on a label card under a print */
const Label: React.FC<{ o: WObj; local: number }> = ({ o, local }) => {
  const p = o.scene.params;
  const name = o.scene.type === "spot" ? (p.name || p.cap) : p.cap;
  if (!name || o.kind !== "print") return null;
  const t = interpolate(local, [0.55, 1.05], [0, 1], clamp);
  return (
    <div style={{
      position: "absolute", left: -o.w / 2 + 30, top: o.h / 2 + 26, opacity: t, transform: `translateY(${(1 - t) * 18}px) rotate(-0.8deg)`,
      backgroundImage: `url(${staticFile("world/paper.jpg")})`, backgroundSize: "cover", padding: "20px 40px 24px",
      boxShadow: "10px 14px 24px rgba(0,0,0,0.55)"
    }}>
      <div style={{ fontFamily: "PTSerif", fontWeight: 700, fontSize: 92, color: "#1b1915", lineHeight: 1.05, whiteSpace: "nowrap" }}>{name}</div>
      {o.scene.type === "spot" ? (p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 60, color: "#3a342b", marginTop: 6, whiteSpace: "nowrap" }}>{p.sub}</div> : null) : (
        <>
          {p.orig ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 62, color: "#2e2a24", marginTop: 4, whiteSpace: "nowrap" }}>{p.orig}</div> : null}
          {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 58, color: "#4a443a", marginTop: 2, whiteSpace: "nowrap" }}>{p.sub}</div> : null}
        </>
      )}
    </div>
  );
};

/* caption for full-bleed film: screen space, lower left */
const FilmCaption: React.FC<{ scene: Scene; local: number; w: number }> = ({ scene, local, w }) => {
  const p = scene.params;
  if (!p.cap) return null;
  const t = interpolate(local, [0.9, 1.4], [0, 1], clamp) * w;
  return (
    <div style={{ position: "absolute", left: 96, bottom: 92, opacity: t, transform: `translateX(${(1 - t) * -30}px)` }}>
      <div style={{ width: 110, height: 5, background: "#b32a24", marginBottom: 14 }} />
      <div style={{ fontFamily: "PTSerif", fontWeight: 700, fontSize: 56, color: "#f3eee4", textShadow: "0 3px 18px #000" }}>{p.cap}</div>
      {p.orig ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 34, color: "#d6cfc1", textShadow: "0 2px 12px #000" }}>{p.orig}</div> : null}
      {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 30, color: "#bdb5a6", textShadow: "0 2px 12px #000" }}>{p.sub}</div> : null}
    </div>
  );
};

/* ---------- overlays ---------- */

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const k = Math.floor(f / 2) % 6;
  return <Img src={staticFile(`world/grain_${k}.png`)} style={{ position: "absolute", inset: 0, width: W, height: H, opacity: 0.075, mixBlendMode: "overlay" }} />;
};

const Lighting: React.FC = () => (
  <>
    {/* warm desk lamp from the upper left, soft glow */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 85% at 32% 30%, rgba(255,214,160,0.10) 0%, rgba(255,214,160,0.03) 45%, rgba(0,0,0,0) 70%)", mixBlendMode: "screen" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 80% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
  </>
);

/* ---------- the world ---------- */

export const World: React.FC<{ timeline: Timeline }> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const objs = React.useMemo(() => layoutWorld(timeline.scenes), [timeline]);
  const cam = cameraAt(objs, t);
  const prev = cameraAt(objs, t - 1 / fps);
  const weights = focusWeights(objs, t);
  // screen-space velocity for motion blur
  const vx = (cam.x - prev.x) * cam.s, vy = (cam.y - prev.y) * cam.s;
  const vz = Math.abs(Math.log(cam.s / prev.s)) * 900;
  const bx = Math.min(16, Math.abs(vx) * 0.32 + vz * 0.15), by = Math.min(16, Math.abs(vy) * 0.32 + vz * 0.15);
  const blur = bx > 0.6 || by > 0.6;
  const R = Math.hypot(W, H) / 2 / cam.s + 40; // world radius visible on screen
  const cur = cam.idx;
  return (
    <AbsoluteFill style={{ backgroundColor: "#140d08", overflow: "hidden" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id="mblur" x="-5%" y="-5%" width="110%" height="110%">
          <feGaussianBlur stdDeviation={`${bx.toFixed(2)} ${by.toFixed(2)}`} />
        </filter>
      </svg>
      <AbsoluteFill style={{ filter: blur ? "url(#mblur)" : undefined }}>
        <div style={{
          position: "absolute", left: 0, top: 0, width: 0, height: 0,
          transform: `translate(${W / 2 + cam.hx}px, ${H / 2 + cam.hy}px) rotate(${-cam.r}deg) scale(${cam.s}) translate(${-cam.x}px, ${-cam.y}px)`,
        }}>
          {/* desk surface, world-locked, drawn only where the camera looks */}
          <div style={{
            position: "absolute", left: cam.x - R, top: cam.y - R, width: 2 * R, height: 2 * R,
            backgroundImage: `url(${staticFile("world/desk.jpg")})`, backgroundSize: "1600px 1600px",
            backgroundPosition: `${-(cam.x - R)}px ${-(cam.y - R)}px`,
          }} />
          {objs.map((o, i) => {
            if (Math.abs(i - cur) > 3) return null;
            if (Math.abs(o.x - cam.x) > R + o.w || Math.abs(o.y - cam.y) > R + o.h) return null;
            const startF = Math.round(o.scene.start * fps);
            const durF = Math.max(1, Math.round(o.scene.dur * fps));
            const f = frame - startF, local = f / fps;
            const w = weights[i] ?? 0;
            const dof = (1 - w) * 2.2;
            return (
              <div key={o.scene.id + "_" + i} style={{
                position: "absolute", left: o.x, top: o.y, transform: `rotate(${o.rot}deg)`,
                filter: `brightness(${0.42 + 0.58 * w})${dof > 0.3 ? ` blur(${dof.toFixed(1)}px)` : ""}`,
              }}>
                {o.kind === "print" ? <Print o={o} local={local} /> : o.kind === "card" ? <Card o={o} local={local} /> : o.kind === "film" ? <Film o={o} f={f} durF={durF} /> : <Sheet o={o} f={f} durF={durF} />}
                <Label o={o} local={local} />
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      {objs[cur] && objs[cur].kind === "film" ? (
        <FilmCaption scene={objs[cur].scene} local={t - objs[cur].scene.start} w={weights[cur] ?? 0} />
      ) : null}
      <Lighting />
      <Grain />
    </AbsoluteFill>
  );
};
