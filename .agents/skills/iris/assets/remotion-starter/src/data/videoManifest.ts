import { IrisVideoManifest } from "../types";
import projectConfig from "./projectConfig.json";

export const videoManifest: IrisVideoManifest = {
  title: projectConfig.title,
  captionStyle: "pop-outline",
  scenes: [
    {
      id: "scene-1-intro",
      preset:
        (projectConfig.preset as IrisVideoManifest["scenes"][number]["preset"]) ||
        "pop-up-story",
      durationInFrames: 150,
      backdrop: "office",
      transition: "book-flip",
      headline: "Iris Video Studio",
      subheadline: "Story-driven Remotion template ready for assets",
      layers: [
        {
          id: "hero-placeholder",
          label: "Character / Hero Cutout",
          xPercent: 50,
          yPercent: 78,
          widthPx: 380,
          delayFrames: 8,
          idleBob: true,
          groundShadow: true,
        },
      ],
      toasts: [
        {
          id: "toast-1",
          title: "Audio-First Timeline",
          subtitle: "Replace with generated VO + captions JSON",
          tone: "accent",
          delayFrames: 24,
        },
      ],
    },
  ],
};
