import React from "react";
import {
  AbsoluteFill, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame,
} from "remotion";
import type { Scene } from "../Main";
import { MapScene } from "./MapScene";

export const EN = () => (globalThis as any).__LANG === "en";
const RED = "#a3141c";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = (t: number) => 1 - Math.pow(1 - t, 3);
const FsCtx = React.createContext(false);

/* ---------- shared bits ---------- */

export const Strip: React.FC<{ text: string; style?: React.CSSProperties; size?: number }> = ({ text, style, size = 20 }) => (
  <div style={{
    backgroundImage: `url(${staticFile("static/strip.jpg")})`, backgroundSize: "cover",
    padding: "5px 14px", fontFamily: "PTMono", fontSize: size, letterSpacing: 2, color: "#1d1b17",
    boxShadow: "0 3px 10px rgba(0,0,0,0.55)", whiteSpace: "nowrap", ...style,
  }}>{text}</div>
);

const Typewriter: React.FC<{ text: string; startF: number; cps?: number }> = ({ text, startF, cps = 28 }) => {
  const f = useCurrentFrame();
  const n = Math.max(0, Math.floor(((f - startF) / 30) * cps));
  return <>{text.slice(0, n)}<span style={{ opacity: 0 }}>{text.slice(n)}</span></>;
};

/* ---------- photo / footage card ---------- */

const FullFrame: React.FC<{ scene: Scene; durF: number; video?: boolean }> = ({ scene, durF, video }) => {
  const f = useCurrentFrame();
  const p = scene.params;
  const isMap = !!p.map;
  const tall = !video && !isMap && (scene.aspect || 1.5) < 1.25;
  const z0 = p.closeup ? 1.35 : 1.04, z1 = p.closeup ? 1.5 : 1.14;
  const z = isMap ? 1 : interpolate(f, [0, durF], [z0, z1]);
  const dx = isMap ? 0 : interpolate(f, [0, durF], [-20, 20]) * (random(`fx${scene.id}`) > 0.5 ? 1 : -1);
  const filt = isMap ? undefined : video ? "grayscale(1) contrast(1.12) brightness(0.95)" : "grayscale(1) contrast(1.1) sepia(0.12) brightness(0.92)";
  const media = video ? (
    <OffthreadVideo src={staticFile(scene.media!)} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: filt, transform: `scale(${z}) translateX(${dx}px)` }} />
  ) : tall ? (
    <>
      <Img src={staticFile(scene.media!)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: `${filt} blur(28px) brightness(0.55)`, transform: "scale(1.15)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <Img src={staticFile(scene.media!)} style={{ height: "100%", width: "auto", filter: filt, boxShadow: "0 0 80px rgba(0,0,0,0.9)",
          transform: `scale(${interpolate(f, [0, durF], [1.0, 1.06])})`, transformOrigin: "50% 30%" }} />
      </AbsoluteFill>
    </>
  ) : (
    <Img src={staticFile(scene.media!)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 35%", filter: filt, transform: `scale(${z}) translateX(${dx}px)`, transformOrigin: "50% 35%" }} />
  );
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {media}
      {isMap ? null : <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,0.6) 100%)" }} />}
      {!isMap && p.tag ? <Strip text={p.tag} size={24} style={{ position: "absolute", top: 60, left: "50%", transform: "translateX(-50%) rotate(-1deg)" }} /> : null}
      {!isMap && p.corner ? <div style={{ position: "absolute", top: 50, right: 80 }}><CornerLabel text={p.corner} inline /></div> : null}
      {!isMap && p.cap ? (
        <div style={{ position: "absolute", bottom: 70, left: 90, background: "rgba(10,10,10,0.82)", padding: "10px 22px", borderLeft: "5px solid #a3141c" }}>
          <div style={{ fontFamily: "PTSerif", fontSize: 38, color: "#f1ede4" }}>{p.cap}</div>
          {p.orig ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 24, color: "#cfc8ba" }}>{p.orig}</div> : null}
          {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 20, color: "#a9a294" }}>{p.sub}</div> : null}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const Card: React.FC<{ scene: Scene; durF: number; video?: boolean }> = ({ scene, durF, video }) => {
  const f = useCurrentFrame();
  const p = scene.params;
  const aspect = scene.aspect || 1.33;
  const maxW = video ? 1240 : 1120, maxH = video ? 760 : 740;
  let w = maxW, h = w / aspect;
  if (h > maxH) { h = maxH; w = h * aspect; }
  const rot = (random(`r${scene.id}`) - 0.5) * (video ? 2 : 5);
  const zoom = interpolate(f, [0, durF], [1.0, 1.07]);
  const dx = (random(`x${scene.id}`) - 0.5) * 40;
  const drift = interpolate(f, [0, durF], [-dx / 2, dx / 2]);
  const hasCap = !!p.cap;
  const yOff = hasCap ? -30 : 0;
  const border = video ? 10 : 16;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{
        position: "relative", width: w + border * 2, height: h + border * 2,
        transform: `translate(${drift}px, ${yOff}px) rotate(${rot}deg) scale(${zoom})`,
        background: video ? "#111" : "#ece6d8", padding: border, boxSizing: "border-box",
        boxShadow: "0 25px 60px rgba(0,0,0,0.75), 0 4px 12px rgba(0,0,0,0.6)",
      }}>
        <div style={{ position: "relative", width: w, height: h, overflow: "hidden", background: "#222" }}>
          {video && scene.media ? (
            <OffthreadVideo src={staticFile(scene.media)} muted
              style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.12) brightness(0.95)" }} />
          ) : scene.media ? (
            <Img src={staticFile(scene.media)}
              style={{
                width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.08) sepia(0.12)",
                transform: p.closeup ? `scale(${interpolate(f, [0, durF], [1.6, 1.75])})` : undefined, transformOrigin: "50% 32%",
              }} />
          ) : null}
          <div style={{
            position: "absolute", inset: 0,
            background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)",
          }} />
        </div>
        {p.tag ? (
          <Strip text={p.tag} style={{ position: "absolute", top: -18, left: "50%", transform: "translateX(-50%) rotate(-1deg)" }} />
        ) : null}
        {p.corner ? <CornerLabel text={p.corner} /> : null}
        {hasCap ? (
          <div style={{
            position: "absolute", bottom: -64, left: "50%", transform: "translateX(-50%) rotate(1deg)",
            backgroundImage: `url(${staticFile("static/strip.jpg")})`, backgroundSize: "cover",
            padding: "6px 22px 8px", textAlign: "center", boxShadow: "0 4px 12px rgba(0,0,0,0.6)", whiteSpace: "nowrap",
          }}>
            <div style={{ fontFamily: "PTSerif", fontSize: 30, color: "#1b1915" }}>{p.cap}</div>
            {p.orig ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 21, color: "#2e2a24", marginTop: -2 }}>{p.orig}</div> : null}
            {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 17, color: "#4a443a" }}>{p.sub}</div> : null}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const CornerLabel: React.FC<{ text: string; inline?: boolean }> = ({ text, inline }) => {
  const [a, b] = text.split(" · ").length > 1 && text.includes(" · ") && text.split(" · ")[1].match(/[а-яa-z]/)
    ? [text.split(" · ")[0], text.split(" · ").slice(1).join(" · ")] : [text, ""];
  return (
    <div style={{
      position: inline ? "relative" : "absolute", top: inline ? 0 : 10, right: inline ? 0 : -40, background: "rgba(12,12,12,0.92)", padding: "8px 14px",
      boxShadow: "0 4px 14px rgba(0,0,0,0.6)", maxWidth: 420,
    }}>
      <div style={{ fontFamily: "PTSerif", fontSize: 21, color: "#eee", letterSpacing: 1 }}>{a}</div>
      {b ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 15, color: "#aaa" }}>{b}</div> : null}
    </div>
  );
};

/* ---------- text cards ---------- */

const TitleCard: React.FC<{ scene: Scene }> = ({ scene }) => {
  const f = useCurrentFrame();
  const { a, b } = scene.params;
  const aOp = interpolate(f, [4, 18], [0, 1], clamp);
  const boxW = ease(interpolate(f, [14, 26], [0, 1], clamp));
  const k = React.useContext(FsCtx) ? 1.35 : 1;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", padding: 120 }}>
      {scene.media ? <BgPhoto scene={scene} /> : null}
      {a ? <div style={{
        fontFamily: "PTSerif", fontSize: 64 * k, color: "#f1ede4", letterSpacing: 2, textAlign: "center", maxWidth: 1700,
        opacity: aOp, textShadow: "0 3px 18px rgba(0,0,0,0.8)", lineHeight: 1.15,
      }}>{a}</div> : null}
      {b ? <div style={{ marginTop: 14, position: "relative", display: "inline-block" }}>
        <div style={{
          position: "absolute", inset: 0, background: RED, transformOrigin: "left center",
          transform: `scaleX(${boxW})`, boxShadow: "0 6px 20px rgba(0,0,0,0.5)",
        }} />
        <div style={{
          position: "relative", fontFamily: "PTSerif", fontSize: 46 * k, color: "#fff", letterSpacing: 2,
          padding: "6px 20px", textAlign: "center", maxWidth: 1500,
        }}><Typewriter text={b} startF={20} cps={34} /></div>
      </div> : null}
    </AbsoluteFill>
  );
};

const BgPhoto: React.FC<{ scene: Scene }> = ({ scene }) => (
  <AbsoluteFill style={{ opacity: 0.18 }}>
    <Img src={staticFile(scene.media!)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) blur(2px)" }} />
  </AbsoluteFill>
);

const SayCard: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [2, 22], [0, 1], clamp);
  const s = interpolate(f, [0, durF], [1, 1.04]);
  const k = React.useContext(FsCtx) ? 1.35 : 1;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: 140 }}>
      <div style={{
        fontFamily: "PTSerif", fontSize: 62 * k, color: "#f1ede4", letterSpacing: 2.5, textAlign: "center",
        opacity: op, transform: `scale(${s})`, textShadow: "0 3px 18px rgba(0,0,0,0.85)", lineHeight: 1.2, maxWidth: 1650,
      }}>{scene.params.t}</div>
    </AbsoluteFill>
  );
};

const NumCard: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [2, 20], [0, 1], clamp);
  const s = interpolate(f, [0, durF], [0.98, 1.05]);
  const subOp = interpolate(f, [16, 32], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
      <div style={{
        fontFamily: "OldStandard", fontSize: 170, color: "#ece7dc", opacity: op, transform: `scale(${s})`,
        textShadow: "0 6px 30px rgba(0,0,0,0.9)", lineHeight: 1, whiteSpace: "nowrap",
      }}>{scene.params.n}</div>
      <div style={{
        fontFamily: "PTSerif", fontStyle: "italic", fontSize: 30, color: "#bdb6a8", letterSpacing: 3,
        textTransform: "uppercase", marginTop: 18, opacity: subOp, maxWidth: 1400, textAlign: "center",
      }}>{scene.params.s}</div>
    </AbsoluteFill>
  );
};

const CardsScene: React.FC<{ scene: Scene }> = ({ scene }) => {
  const f = useCurrentFrame();
  const items = (scene.params.items || "").split(";");
  const fs = React.useContext(FsCtx);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "row", gap: fs ? 24 : 40, ...(fs ? { padding: 0 } : {}) }}>
      {items.map((it, i) => {
        const t = interpolate(f, [6 + i * 12, 20 + i * 12], [0, 1], clamp);
        const m = it.match(/^(\d+)\s+(.*)$/);
        const num = m ? m[1] : "", label = m ? m[2] : it;
        return (
          <div key={i} style={{
            width: fs ? (1920 - 24 * (items.length + 1)) / items.length : items.length > 3 ? 330 : 360, minHeight: fs ? 1032 : 300, opacity: t,
            transform: `translateY(${(1 - ease(t)) * 40}px) rotate(${(random(`c${scene.id}${i}`) - 0.5) * 5}deg)`,
            backgroundImage: `url(${staticFile("static/paper.jpg")})`, backgroundSize: "cover",
            boxShadow: "0 18px 40px rgba(0,0,0,0.7)", display: "flex", flexDirection: "column",
            alignItems: "center", justifyContent: "center", padding: 24, boxSizing: "border-box",
          }}>
            {num ? <div style={{ fontFamily: "OldStandard", fontSize: fs ? 200 : 110, color: "#1d1b17", lineHeight: 1 }}>{num}</div> : null}
            <div style={{
              fontFamily: "PTMono", fontSize: (num ? 24 : 30) * (fs ? 1.6 : 1), color: "#1d1b17", letterSpacing: 2, marginTop: num ? 20 : 0,
              textAlign: "center", lineHeight: 1.35,
            }}>{label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const PaperSheet: React.FC<{ scene: Scene; children: React.ReactNode; width?: number }> = ({ scene, children, width = 1150 }) => {
  const f = useCurrentFrame();
  const fs = React.useContext(FsCtx);
  const t = ease(interpolate(f, [0, 18], [0, 1], clamp));
  if (fs) return (
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile("static/paper.jpg")})`, backgroundSize: "cover", overflow: "hidden" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(40,25,10,0.45) 100%)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: interpolate(f, [0, 10], [0, 1], clamp) }}>
        <div style={{ width, position: "relative", padding: "40px 70px", boxSizing: "border-box",
          transform: `scale(${1.32 * interpolate(f, [0, 240], [1, 1.03], clamp)})` }}>{children}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{
        width, minHeight: 620, position: "relative",
        transform: `translateY(${(1 - t) * 60}px) rotate(${(random(`p${scene.id}`) - 0.5) * 3}deg) scale(${interpolate(f, [0, 240], [1, 1.04], clamp)})`,
        backgroundImage: `url(${staticFile("static/paper.jpg")})`, backgroundSize: "cover",
        boxShadow: "0 25px 60px rgba(0,0,0,0.8)", padding: "50px 70px", boxSizing: "border-box",
      }}>{children}</div>
    </AbsoluteFill>
  );
};

const LedgerScene: React.FC<{ scene: Scene }> = ({ scene }) => {
  const f = useCurrentFrame();
  const rows = (scene.params.rows || "").split(";").map((r) => r.split(":"));
  return (
    <PaperSheet scene={scene}>
      <div style={{ position: "absolute", left: 110, top: 0, bottom: 0, width: 2, background: "rgba(170,30,30,0.6)" }} />
      <div style={{ fontFamily: "PTSerif", fontWeight: 700, fontSize: 36, letterSpacing: 4, color: "#2a2620", textAlign: "center" }}>
        {scene.params.title || (EN() ? "INVOICE" : "РАХУНОК")}
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "PTMono", fontSize: 18, color: "#6b6356", margin: "24px 0 8px 60px" }}>
        <span>{EN() ? "ITEM" : "СТАТТЯ"}</span><span>{EN() ? "AMOUNT" : "СУМА"}</span>
      </div>
      {rows.map(([k, v], i) => {
        const st = 14 + i * 26;
        return (
          <div key={i} style={{
            display: "flex", justifyContent: "space-between", alignItems: "baseline",
            borderBottom: "1px solid rgba(60,80,140,0.35)", padding: "14px 0 6px 60px",
            fontFamily: "Caveat", fontSize: 48, color: "#1f2a52",
            opacity: interpolate(f, [st, st + 8], [0, 1], clamp),
          }}>
            <span><Typewriter text={k} startF={st} cps={30} /></span>
            <span style={{ color: v?.startsWith("−") || (v === "ні" || v === "no" || v === "nothing") ? "#8d1a1a" : "#1f2a52", marginLeft: 30, whiteSpace: "nowrap" }}>
              <Typewriter text={v || ""} startF={st + 12} cps={30} />
            </span>
          </div>
        );
      })}
      {[...Array(Math.max(0, 5 - rows.length))].map((_, i) => (
        <div key={`e${i}`} style={{ borderBottom: "1px solid rgba(60,80,140,0.35)", height: 66 }} />
      ))}
    </PaperSheet>
  );
};

const DocScene: React.FC<{ scene: Scene }> = ({ scene }) => {
  const f = useCurrentFrame();
  const lines = (scene.params.body || "").split(";");
  return (
    <PaperSheet scene={scene} width={1000}>
      <div style={{ fontFamily: "PTSerif", fontWeight: 700, fontSize: 38, letterSpacing: 3, color: "#211e19", textAlign: "center", lineHeight: 1.25 }}>
        {scene.params.title}
      </div>
      <div style={{ height: 2, background: "#3a352c", margin: "22px 120px 36px" }} />
      {lines.map((l, i) => (
        <div key={i} style={{ fontFamily: "PTMono", fontSize: 32, color: "#26231d", margin: "16px 0", lineHeight: 1.4 }}>
          <Typewriter text={l} startF={14 + i * 22} cps={30} />
        </div>
      ))}
      <div style={{
        position: "absolute", right: 60, bottom: 40, border: `4px solid ${RED}`, color: RED, opacity: interpolate(f, [60, 66], [0, 0.75], clamp),
        fontFamily: "PTMono", fontSize: 26, padding: "6px 16px", transform: "rotate(-8deg)", letterSpacing: 3,
      }}>{EN() ? "ARCHIVE" : "АРХІВ"}</div>
    </PaperSheet>
  );
};

const CaseScene: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const f = useCurrentFrame();
  const tags = (scene.params.tags || "").split(";").filter(Boolean);
  const t = ease(interpolate(f, [0, 16], [0, 1], clamp));
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{
        width: 1500, height: 900, position: "relative",
        transform: `translateY(${(1 - t) * 50}px) scale(${(React.useContext(FsCtx) ? 1.24 : 1) * interpolate(f, [0, durF], [1, 1.04])})`,
        backgroundImage: `url(${staticFile("static/manila.jpg")})`, backgroundSize: "cover",
        boxShadow: "0 30px 70px rgba(0,0,0,0.8)",
      }}>
        <div style={{ position: "absolute", top: 20, left: 30, fontFamily: "PTMono", fontSize: 24, letterSpacing: 5, color: "#4a3a1c" }}>СПРАВА №{String(scene.id).padStart(3, "0")}</div>
        <div style={{
          position: "absolute", left: 120, top: 120, width: 470, height: 600, background: "#ece6d8", padding: 14,
          boxShadow: "0 12px 30px rgba(0,0,0,0.55)", transform: "rotate(-2deg)",
        }}>
          <div style={{ width: "100%", height: "100%", overflow: "hidden", background: "#333" }}>
            {scene.media ? <Img src={staticFile(scene.media)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.1)" }} /> : null}
          </div>
          <div style={{ position: "absolute", top: -22, left: 190, width: 60, height: 70, border: "5px solid #8b8b8b", borderRadius: 14, borderBottom: "none" }} />
        </div>
        <Strip text={scene.params.name || ""} size={30} style={{ position: "absolute", left: 160, top: 760, transform: "rotate(-1.5deg)", fontFamily: "PTSerif", letterSpacing: 1 }} />
        <div style={{ position: "absolute", left: 700, top: 160, display: "flex", flexDirection: "column", gap: 28 }}>
          {tags.map((tg, i) => {
            const st = 18 + i * 22;
            return (
              <div key={i} style={{ opacity: interpolate(f, [st, st + 6], [0, 1], clamp), transform: `rotate(${(random(`t${scene.id}${i}`) - 0.5) * 3}deg)` }}>
                <Strip text={tg} size={26} />
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- spotlight on a face ---------- */
const SpotScene: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const f = useCurrentFrame();
  const p = scene.params;
  if (!scene.media) return <Card scene={scene} durF={durF} />;
  const fx = Number(p.fx || 50), fy = Number(p.fy || 33);
  const r = interpolate(f, [0, 30], [90, 24], { extrapolateRight: "clamp" });
  const dim = interpolate(f, [0, 30], [0, 0.78], { extrapolateRight: "clamp" });
  const z = interpolate(f, [0, durF], [1.02, 1.16]);
  const lab = interpolate(f, [24, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const filt = "grayscale(1) contrast(1.1) sepia(0.12) brightness(0.95)";
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Img src={staticFile(scene.media)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: `${filt} blur(30px) brightness(0.45)`, transform: "scale(1.2)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", transform: `scale(${z})`, transformOrigin: `${fx}% ${fy}%` }}>
        <div style={{ position: "relative", height: "100%" }}>
          <Img src={staticFile(scene.media)} style={{ height: "100%", width: "auto", display: "block", filter: filt }} />
          <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at ${fx}% ${fy}%, rgba(0,0,0,0) ${r}%, rgba(0,0,0,${dim}) ${r + 9}%)` }} />
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 110, bottom: 110, opacity: lab, transform: `translateX(${(1 - lab) * -40}px)` }}>
        <div style={{ width: 120 * lab, height: 4, background: "#c9302c", marginBottom: 14 }} />
        <div style={{ fontFamily: "PTSerif", fontSize: 58, color: "#f1ede4", textShadow: "0 3px 18px #000" }}>{p.name || p.cap}</div>
        {p.sub ? <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 28, color: "#cfc8ba", textShadow: "0 2px 12px #000", marginTop: 6 }}>{p.sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- sourced quote, words appear ---------- */
const QuoteScene: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const f = useCurrentFrame();
  const p = scene.params;
  const words = String(p.text || "").split(/\s+/).filter(Boolean);
  const shown = interpolate(f, [12, Math.max(30, durF * 0.6)], [0, words.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const att = interpolate(f, [durF * 0.6, durF * 0.6 + 15], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const z = interpolate(f, [0, durF], [1.0, 1.1]);
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0a09", overflow: "hidden" }}>
      {scene.media ? (
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: "44%", overflow: "hidden" }}>
          <Img src={staticFile(scene.media)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 30%", filter: "grayscale(1) contrast(1.1) brightness(0.85)", transform: `scale(${z})` }} />
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(90deg, rgba(11,10,9,0) 55%, rgba(11,10,9,1) 100%)" }} />
        </div>
      ) : null}
      <div style={{ position: "absolute", left: scene.media ? "47%" : "12%", right: "8%", top: 0, bottom: 0, display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <div style={{ fontFamily: "PTSerif", fontSize: 140, color: "#a3141c", lineHeight: 0.6, height: 70 }}>“</div>
        <div style={{ fontFamily: "PTSerif", fontStyle: "italic", fontSize: 60, lineHeight: 1.3, color: "#f1ede4" }}>
          {words.map((w, i) => (
            <span key={i} style={{ opacity: interpolate(shown - i, [0, 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{w} </span>
          ))}
        </div>
        <div style={{ marginTop: 34, opacity: att, fontFamily: "PTSerif", fontSize: 30, color: "#c9a254", letterSpacing: 1 }}>— {p.who}</div>
      </div>
    </AbsoluteFill>
  );
};

export const SceneView: React.FC<{ scene: Scene; durF: number; fs?: boolean }> = ({ scene, durF, fs }) => (
  <FsCtx.Provider value={!!fs}><SceneInner scene={scene} durF={durF} fs={!!fs} /></FsCtx.Provider>
);

const SceneInner: React.FC<{ scene: Scene; durF: number; fs: boolean }> = ({ scene, durF, fs }) => {
  const full = fs || !!scene.params.full;
  switch (scene.type) {
    case "photo": return full && scene.media ? <FullFrame scene={scene} durF={durF} /> : <Card scene={scene} durF={durF} />;
    case "foot": return scene.media ? (full ? <FullFrame scene={scene} durF={durF} video /> : <Card scene={scene} durF={durF} video />) : <Card scene={scene} durF={durF} />;
    case "title": return <TitleCard scene={scene} />;
    case "say": return <SayCard scene={scene} durF={durF} />;
    case "num": return <NumCard scene={scene} durF={durF} />;
    case "cards": return <CardsScene scene={scene} />;
    case "ledger": return <LedgerScene scene={scene} />;
    case "doc": return <DocScene scene={scene} />;
    case "case": return <CaseScene scene={scene} durF={durF} />;
    case "map": return <MapScene scene={scene} durF={durF} />;
    case "spot": return <SpotScene scene={scene} durF={durF} />;
    case "quote": return <QuoteScene scene={scene} durF={durF} />;
    default: return null;
  }
};
