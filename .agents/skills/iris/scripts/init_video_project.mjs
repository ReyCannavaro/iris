#!/usr/bin/env node
/**
 * Scaffold a new Iris Remotion video project from assets/remotion-starter.
 * Usage:
 *   node init_video_project.mjs --slug my-video --preset pop-up-story --ratio 9:16 --fps 30
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const RATIO_DIMENSIONS = {
  "9:16": { width: 1080, height: 1920 },
  "16:9": { width: 1920, height: 1080 },
  "1:1": { width: 1080, height: 1080 },
};

function parseArgs(argv) {
  const args = {
    slug: "",
    title: "",
    preset: "pop-up-story",
    ratio: "9:16",
    fps: 30,
    outDir: "",
  };
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (!token.startsWith("--")) continue;
    const key = token.slice(2);
    const val = argv[i + 1];
    if (val === undefined || val.startsWith("--")) continue;
    if (key === "slug") args.slug = val;
    if (key === "title") args.title = val;
    if (key === "preset") args.preset = val;
    if (key === "ratio") args.ratio = val;
    if (key === "fps") args.fps = Number(val) || 30;
    if (key === "out-dir") args.outDir = val;
    i += 1;
  }
  return args;
}

function sanitizeSlug(raw) {
  return raw
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9-_]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === "node_modules" || entry.name === "out") continue;
    const srcPath = path.join(src, entry.name);
    const dstPath = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      copyDir(srcPath, dstPath);
    } else {
      fs.copyFileSync(srcPath, dstPath);
    }
  }
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  const slug = sanitizeSlug(opts.slug);
  if (!slug) {
    console.error("Error: --slug is required (e.g. --slug anak-smk-masuk-ptn).");
    process.exit(1);
  }

  const dims = RATIO_DIMENSIONS[opts.ratio] || RATIO_DIMENSIONS["9:16"];
  const starterDir = path.resolve(__dirname, "..", "assets", "remotion-starter");
  const irisRoot = path.resolve(__dirname, "..", "..", "..", "..");
  const targetDir = opts.outDir
    ? path.resolve(opts.outDir)
    : path.join(irisRoot, "projects", slug);

  if (fs.existsSync(targetDir)) {
    console.error(`Error: Target directory already exists: ${targetDir}`);
    process.exit(1);
  }

  copyDir(starterDir, targetDir);

  for (const sub of ["audio", "images", "sfx"]) {
    fs.mkdirSync(path.join(targetDir, "public", "assets", sub), { recursive: true });
  }

  const pkgPath = path.join(targetDir, "package.json");
  const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf-8"));
  pkg.name = `iris-video-${slug}`;
  fs.writeFileSync(pkgPath, `${JSON.stringify(pkg, null, 2)}\n`, "utf-8");

  const configPath = path.join(targetDir, "src", "data", "projectConfig.json");
  fs.mkdirSync(path.dirname(configPath), { recursive: true });
  const config = {
    slug,
    title: opts.title || slug,
    preset: opts.preset,
    ratio: opts.ratio,
    width: dims.width,
    height: dims.height,
    fps: opts.fps,
  };
  fs.writeFileSync(configPath, `${JSON.stringify(config, null, 2)}\n`, "utf-8");

  console.log(
    JSON.stringify(
      {
        status: "created",
        projectDir: targetDir,
        config,
        nextSteps: [
          `cd "${targetDir}"`,
          "npm install",
          "npx remotion studio",
        ],
      },
      null,
      2
    )
  );
}

main();
