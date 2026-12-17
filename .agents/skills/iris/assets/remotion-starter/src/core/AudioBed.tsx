import React from "react";
import { Audio, Sequence, staticFile } from "remotion";
import { AudioCue } from "../types";

interface AudioBedProps {
  voiceoverSrc?: string;
  sfxCues?: AudioCue[];
}

export const AudioBed: React.FC<AudioBedProps> = ({
  voiceoverSrc,
  sfxCues = [],
}) => {
  return (
    <>
      {voiceoverSrc ? <Audio src={staticFile(voiceoverSrc)} volume={1} /> : null}
      {sfxCues.map((cue, index) => (
        <Sequence
          key={`${cue.src}-${cue.frame}-${index}`}
          from={Math.max(0, cue.frame)}
          durationInFrames={90}
        >
          <Audio src={staticFile(cue.src)} volume={cue.volume ?? 0.55} />
        </Sequence>
      ))}
    </>
  );
};
