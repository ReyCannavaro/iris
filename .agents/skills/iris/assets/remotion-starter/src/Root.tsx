import React from "react";
import { Composition } from "remotion";
import { MainVideo } from "./compositions/MainVideo";
import projectConfig from "./data/projectConfig.json";
import { videoManifest } from "./data/videoManifest";

export const RemotionRoot: React.FC = () => {
  const totalFrames = Math.max(
    1,
    videoManifest.scenes.reduce((acc, s) => acc + s.durationInFrames, 0)
  );

  return (
    <Composition
      id="MainVideo"
      component={MainVideo}
      durationInFrames={totalFrames}
      fps={projectConfig.fps || 30}
      width={projectConfig.width || 1080}
      height={projectConfig.height || 1920}
      defaultProps={{ manifest: videoManifest }}
    />
  );
};
