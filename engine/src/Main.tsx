import React, { useEffect, useState } from "react";
import {
  AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate,
  staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { SceneView } from "./scenes/SceneView";
import { DateOverlay, DateItem } from "./DateOverlay";
import { World } from "./world/World";

export type Scene = {
  id: number; type: string; params: Record<string, string>;
  start: number; dur: number; media?: string; media2?: string; aspect?: number;
};
export type Timeline = { total: number; scenes: Scene[]; vo: string; music?: string; musicVolume?: number; dates?: DateItem[]; fullscreen?: boolean; world?: boolean };

export const FADE = 12; // crossfade frames

const fontCss = `
@font-face { font-family: 'Playfair'; src: url('${staticFile("fonts/PlayfairDisplay.ttf")}'); font-weight: 400 900; }
@font-face { font-family: 'PTSerif'; src: url('${staticFile("fonts/PTSerif-Regular.ttf")}'); }
@font-face { font-family: 'PTSerif'; font-style: italic; src: url('${staticFile("fonts/PTSerif-Italic.ttf")}'); }
@font-face { font-family: 'PTSerif'; font-weight: 700; src: url('${staticFile("fonts/PTSerif-Bold.ttf")}'); }
@font-face { font-family: 'PTMono'; src: url('${staticFile("fonts/PTMono.ttf")}'); }
@font-face { font-family: 'Oswald'; font-weight: 500; src: url('${staticFile("fonts/oswald-cyrillic-500-normal.woff2")}') format('woff2'); unicode-range: U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116; }
@font-face { font-family: 'Oswald'; font-weight: 500; src: url('${staticFile("fonts/oswald-latin-500-normal.woff2")}') format('woff2'); unicode-range: U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
@font-face { font-family: 'Oswald'; font-weight: 700; src: url('${staticFile("fonts/oswald-cyrillic-700-normal.woff2")}') format('woff2'); unicode-range: U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116; }
@font-face { font-family: 'Oswald'; font-weight: 700; src: url('${staticFile("fonts/oswald-latin-700-normal.woff2")}') format('woff2'); unicode-range: U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
@font-face { font-family: 'Caveat'; src: url('${staticFile("fonts/Caveat.ttf")}'); }
@font-face { font-family: 'OldStandard'; src: url('${staticFile("fonts/OldStandard-Regular.ttf")}'); }
`;

const useFonts = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const fams = ["700 40px Oswald", "500 40px Oswald", "40px Playfair", "40px PTSerif", "40px PTMono", "40px Caveat", "40px OldStandard"];
    Promise.all(fams.map((f) => (document as any).fonts.load(`${f}`, "ТРАВНЯ 1941")))
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / 30;
  // very slow drift of the smoke texture
  const x = Math.sin(t / 37) * 60 - 60;
  const y = Math.cos(t / 53) * 40 - 40;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0b", overflow: "hidden" }}>
      <Img src={staticFile("static/smoke.jpg")}
        style={{ position: "absolute", width: 2100, height: 1181, left: x - 30, top: y - 20, opacity: 1 }} />
    </AbsoluteFill>
  );
};

const Logo: React.FC = () => (
  <div style={{
    position: "absolute", right: 34, bottom: 30, width: 54, height: 54, borderRadius: 27,
    border: "2px solid rgba(201,162,84,0.55)", color: "rgba(201,162,84,0.7)",
    fontFamily: "Playfair", fontSize: 21, fontWeight: 700, display: "flex",
    alignItems: "center", justifyContent: "center", letterSpacing: 1,
  }}>{(globalThis as any).__LANG === "en" ? "DW" : "РІ"}</div>
);

export const Main: React.FC<{ timeline: Timeline; from: number; to: number }> = ({ timeline, from }) => {
  useFonts();
  const { fps } = useVideoConfig();
  const offset = Math.floor((from || 0) * fps);
  if (!timeline) return null;
  (globalThis as any).__LANG = (timeline as any).lang || "uk";
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0b" }}>
      <style>{fontCss}</style>
      <Sequence from={-offset}>
        {timeline.world ? <World timeline={timeline} /> : <Background />}
        {timeline.world ? null : timeline.scenes.map((s, i) => {
          const startF = Math.round(s.start * fps);
          const durF = Math.max(1, Math.round(s.dur * fps)) + FADE;
          return (
            <Sequence key={s.id} from={startF} durationInFrames={durF} name={`${s.id}-${s.type}`}>
              <SceneWrap durF={durF} first={i === 0}>
                <SceneView scene={s} durF={durF} fs={!!timeline.fullscreen} />
              </SceneWrap>
            </Sequence>
          );
        })}
        <DateOverlay dates={timeline.dates} fps={fps} />
        <Audio src={staticFile(timeline.vo)} />
        {timeline.music ? <Audio src={staticFile(timeline.music)} volume={timeline.musicVolume ?? 0.12} loop /> : null}
      </Sequence>
      <Logo />
    </AbsoluteFill>
  );
};

const SceneWrap: React.FC<{ durF: number; first: boolean; children: React.ReactNode }> = ({ durF, first, children }) => {
  const f = useCurrentFrame();
  const op = Math.min(
    first ? 1 : interpolate(f, [0, FADE], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(f, [durF - FADE, durF], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  return <AbsoluteFill style={{ opacity: op }}>{children}</AbsoluteFill>;
};
