// Entry point for the news-image-20261129 bounty.
//
// It runs the repository's own renderer (render.py, Pillow + DejaVu) and
// writes exactly one image to the output directory as entry.png.
//
// Rules it follows:
//  - Node 22, standard library only, no network.
//  - Deterministic: render.py draws from fixed data, so repeated runs
//    produce byte-identical output.
//  - Bind-mount safe: the output directory is created when missing and
//    nothing inside it is ever deleted, so files the grader pre-placed
//    there are left alone and the run still exits 0.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const renderer = join(here, "render.py");

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });

const run = spawnSync("python3", [renderer, target], { stdio: "inherit" });
if (run.error) {
  console.error(`failed to start python3: ${run.error.message}`);
  process.exit(1);
}
if (run.status !== 0) {
  console.error(`render.py exited with status ${run.status}`);
  process.exit(run.status ?? 1);
}

if (!existsSync(target) || statSync(target).size === 0) {
  console.error(`render.py finished but ${target} is missing or empty`);
  process.exit(1);
}
if (statSync(target).size > 1048576) {
  console.error(`rendered image exceeds the 1 MiB limit: ${target}`);
  process.exit(1);
}

console.log(`wrote ${target} (${statSync(target).size} bytes)`);
