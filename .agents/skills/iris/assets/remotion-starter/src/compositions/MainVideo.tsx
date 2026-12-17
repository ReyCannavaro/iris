import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { AudioBed } from "../core/AudioBed";
import { WordCaption } from "../core/WordCaption";
import { KineticExplainerScene } from "../presets/KineticExplainerScene";
import { PopUpStoryScene } from "../presets/PopUpStoryScene";
import { ShowcaseScene } from "../presets/ShowcaseScene";
import { IrisSceneConfig, IrisVideoManifest } from "../types";

const SceneRenderer: React.FC<{ scene: IrisSceneConfig }> = ({ scene }) => {
  switch (scene.preset) {
    case "kinetic-explainer":
      return <KineticExplainerScene scene={scene} />;
    case "ui-showcase":
      return <ShowcaseScene scene={scene} />;
    case "pop-up-story":
    default:
      return <PopUpStoryScene scene={scene} />;
  }
};

export type MainVideoProps = {
  manifest: IrisVideoManifest;
};

export const MainVideo: React.FC<MainVideoProps> = ({ manifest }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0F172A" }}>
      {manifest.bgmSrc ? (
        <Audio
          src={staticFile(manifest.bgmSrc)}
          volume={manifest.bgmVolume ?? 0.16}
          loop
        />
      ) : null}

      <Series>
        {manifest.scenes.map((scene) => (
          <Series.Sequence
            key={scene.id}
            durationInFrames={Math.max(1, scene.durationInFrames)}
          >
            <AbsoluteFill>
              <SceneRenderer scene={scene} />
              <WordCaption captions={scene.captions} />
              <AudioBed
                voiceoverSrc={scene.voiceoverSrc}
                sfxCues={scene.sfxCues}
              />
            </AbsoluteFill>
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
