import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { AudioBed } from "../core/AudioBed";
import { SceneTransition } from "../core/SceneTransition";
import { WordCaption } from "../core/WordCaption";
import { KineticExplainerScene } from "../presets/KineticExplainerScene";
import { PopUpStoryScene } from "../presets/PopUpStoryScene";
import { ShowcaseScene } from "../presets/ShowcaseScene";
import {
  ComponentRegistry,
  IrisSceneConfig,
  IrisVideoManifest,
} from "../types";

export type MainVideoProps = {
  manifest: IrisVideoManifest;
  componentRegistry?: ComponentRegistry;
};

const SceneRenderer: React.FC<{
  scene: IrisSceneConfig;
  componentRegistry?: ComponentRegistry;
}> = ({ scene, componentRegistry }) => {
  switch (scene.preset) {
    case "kinetic-explainer":
      return <KineticExplainerScene scene={scene} />;
    case "ui-showcase":
      return <ShowcaseScene scene={scene} />;
    case "pop-up-story":
    default:
      return (
        <PopUpStoryScene
          scene={scene}
          componentRegistry={componentRegistry}
        />
      );
  }
};

export const MainVideo: React.FC<MainVideoProps> = ({
  manifest,
  componentRegistry,
}) => {
  const baseBgmVolume = manifest.bgmVolume ?? 0.16;

  // Compute frame ranges with voiceover so BGM ducks automatically during speech
  let cursor = 0;
  const voiceRanges = manifest.scenes.map((scene) => {
    const start = cursor;
    const end = cursor + Math.max(1, scene.durationInFrames);
    cursor = end;
    return { start, end, hasVo: Boolean(scene.voiceoverSrc) };
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0F172A" }}>
      {manifest.bgmSrc ? (
        <Audio
          src={staticFile(manifest.bgmSrc)}
          volume={(f) => {
            const active = voiceRanges.find((r) => f >= r.start && f < r.end);
            return active?.hasVo ? baseBgmVolume * 0.55 : baseBgmVolume;
          }}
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
              <SceneTransition mode={scene.transition ?? "book-flip"}>
                <SceneRenderer
                  scene={scene}
                  componentRegistry={componentRegistry}
                />
              </SceneTransition>
              <WordCaption
                captions={scene.captions}
                captionStyle={
                  scene.captionStyle ?? manifest.captionStyle ?? "pop-outline"
                }
              />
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
