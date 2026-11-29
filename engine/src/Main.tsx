import React, { useEffect, useState } from "react";
import {
  AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate,
  staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { SceneView } from "./scenes/SceneView";

export type Scene = {
  id: number; type: string; params: Record<string, string>;
  start: number; dur: number; media?: string; media2?: string; aspect?: number;
};
export type Timeline = { total: number; scenes: Scene[]; vo: string; music?: string; musicVolume?: number };

export const FADE = 12; // crossfade frames

const fontCss = `
@font-face { font-family: 'Playfair'; src: url('${staticFile("fonts/PlayfairDisplay.ttf")}'); font-weight: 400 900; }
@font-face { font-family: 'PTSerif'; src: url('${staticFile("fonts/PTSerif-Regular.ttf")}'); }
@font-face { font-family: 'PTSerif'; font-style: italic; src: url('${staticFile("fonts/PTSerif-Italic.ttf")}'); }
@font-face { font-family: 'PTSerif'; font-weight: 700; src: url('${staticFile("fonts/PTSerif-Bold.ttf")}'); }
@font-face { font-family: 'PTMono'; src: url('${staticFile("fonts/PTMono.ttf")}'); }
@font-face { font-family: 'Caveat'; src: url('${staticFile("fonts/Caveat.ttf")}'); }
@font-face { font-family: 'OldStandard'; src: url('${staticFile("fonts/OldStandard-Regular.ttf")}'); }
`;

const useFonts = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const fams = ["Playfair", "PTSerif", "PTMono", "Caveat", "OldStandard"];
    Promise.all(fams.map((f) => (document as any).fonts.load(`40px ${f}`)))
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
  }}>РІ</div>
);

export const Main: React.FC<{ timeline: Timeline; from: number; to: number }> = ({ timeline, from }) => {
  useFonts();
  const { fps } = useVideoConfig();
  const offset = Math.floor((from || 0) * fps);
  if (!timeline) return null;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0b" }}>
      <style>{fontCss}</style>
      <Sequence from={-offset}>
        <Background />
        {timeline.scenes.map((s, i) => {
          const startF = Math.round(s.start * fps);
          const durF = Math.max(1, Math.round(s.dur * fps)) + FADE;
          return (
            <Sequence key={s.id} from={startF} durationInFrames={durF} name={`${s.id}-${s.type}`}>
              <SceneWrap durF={durF} first={i === 0}>
                <SceneView scene={s} durF={durF} />
              </SceneWrap>
            </Sequence>
          );
        })}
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
