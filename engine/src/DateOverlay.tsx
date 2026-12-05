import React from "react";
import { Sequence, interpolate, useCurrentFrame } from "remotion";

/* Corner date overlay: bold gold date on a dark plate, typed letter by letter, then fades. */
export type DateItem = { start: number; dur: number; text: string; note?: string; corner: "tl" | "tr" | "bl" | "br" };

const GOLD = "#f5c542";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const CPS = 14;          // characters per second for the date
const NOTE_CPS = 30;

const pos = (c: DateItem["corner"]): React.CSSProperties => {
  switch (c) {
    case "tl": return { top: 44, left: 48 };
    case "tr": return { top: 44, right: 48 };
    case "bl": return { bottom: 52, left: 48 };
    default:   return { bottom: 104, right: 48 };   // clear of the channel logo
  }
};

const Plate: React.FC<{ d: DateItem; durF: number }> = ({ d, durF }) => {
  const f = useCurrentFrame();
  const right = d.corner === "tr" || d.corner === "br";
  const inK = interpolate(f, [0, 9], [0, 1], clamp);
  const wipe = interpolate(f, [durF - 10, durF], [0, 100], clamp);   // wipe away towards the corner
  const typeStart = 7;
  const n = Math.max(0, Math.floor(((f - typeStart) / 30) * CPS));
  const typed = d.text.slice(0, n) || "\u00a0";
  const doneF = typeStart + Math.ceil((d.text.length / CPS) * 30);
  const nN = d.note ? Math.max(0, Math.floor(((f - doneF - 4) / 30) * NOTE_CPS)) : 0;
  const cursorOn = n < d.text.length || (Math.floor(f / 15) % 2 === 0 && f < doneF + 45);
  const bar = <div style={{ width: 8, alignSelf: "stretch", background: GOLD, boxShadow: `0 0 14px ${GOLD}aa` }} />;
  return (
    <div style={{
      position: "absolute", ...pos(d.corner),
      clipPath: right ? `inset(0 0 0 ${wipe}%)` : `inset(0 ${wipe}% 0 0)`, display: "flex", flexDirection: right ? "row-reverse" : "row",
      transform: `translateX(${(1 - inK) * (right ? 40 : -40)}px)`,
      filter: "drop-shadow(0 6px 18px rgba(0,0,0,0.75))",
    }}>
      {bar}
      <div style={{
        background: "linear-gradient(180deg, rgba(14,13,11,0.93), rgba(26,22,14,0.9))", opacity: inK,
        padding: "10px 26px 12px", textAlign: right ? "right" : "left", borderTop: "1px solid rgba(245,197,66,0.35)",
        borderBottom: "1px solid rgba(245,197,66,0.35)",
      }}>
        <div style={{
          fontFamily: "Oswald", fontWeight: 700, fontSize: 58, lineHeight: 1.1, letterSpacing: 3, color: GOLD,
          textShadow: "0 2px 0 #000, 0 0 2px #000, 0 0 22px rgba(245,197,66,0.35)", whiteSpace: "nowrap",
        }}>
          {typed}
          <span style={{ display: "inline-block", width: 0, overflow: "visible", verticalAlign: "top" }}>
            <span style={{ display: "inline-block", width: 5, height: 52, marginLeft: 5, marginTop: 8,
              background: "#fff", opacity: cursorOn ? 0.9 : 0 }} />
          </span>
        </div>
        {d.note ? (
          <div style={{
            fontFamily: "Oswald", fontWeight: 500, fontSize: 25, letterSpacing: 2, color: "#f4efe4", marginTop: 2,
            whiteSpace: "nowrap", textShadow: "0 1px 0 #000",
          }}>
            {d.note.slice(0, nN)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

export const DateOverlay: React.FC<{ dates?: DateItem[]; fps: number }> = ({ dates, fps }) => (
  <>
    {(dates || []).map((d, i) => {
      const s = Math.round(d.start * fps), durF = Math.round(d.dur * fps);
      return (
        <Sequence key={`date${i}`} from={s} durationInFrames={durF} name={`date-${d.text}`}>
          <Plate d={d} durF={durF} />
        </Sequence>
      );
    })}
  </>
);
