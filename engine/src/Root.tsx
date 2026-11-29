import React from "react";
import { Composition, staticFile } from "remotion";
import { Main, Timeline } from "./Main";

export const FPS = 30;

export const Root: React.FC = () => (
  <Composition
    id="Main"
    component={Main}
    width={1920}
    height={1080}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{ timeline: null as unknown as Timeline, from: 0, to: 0 }}
    calculateMetadata={async ({ props }) => {
      const tl: Timeline = await fetch(staticFile("data/timeline.json")).then((r) => r.json());
      const total = Math.ceil(tl.total * FPS);
      const from = props.from ? Math.floor(props.from * FPS) : 0;
      const to = props.to ? Math.ceil(props.to * FPS) : total;
      return { durationInFrames: to - from, props: { ...props, timeline: tl } };
    }}
  />
);
