// news-image-20261129: deliver the rendered front page as /output/entry.png.
//
// The front page (news.png, 1024x1024, drawn at build time by render.py)
// sits beside this file. This program copies it to the output directory
// the grader provides via MAKEFUN_OUTPUT_DIR (default /output/entry.png).
// It never deletes the output directory itself — it only creates it when
// missing and writes the single file alongside whatever is already there.
// Node 22 stdlib only; no network, no other reads.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1024 * 1024; // 1 MiB, per the bounty gate
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const PNG_IEND = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function die(message: string): never {
  console.error(`news-image-20261129: ${message}`);
  process.exit(1);
}

// The bundled image lives next to this script; resolve it relative to the
// module URL so the program works from any working directory.
const scriptDir = new URL(".", import.meta.url).pathname;
const sourcePath = join(scriptDir, "news.png");

if (!existsSync(sourcePath)) die(`bundled image missing: ${sourcePath}`);
const sourceSize = statSync(sourcePath).size;
if (sourceSize > MAX_BYTES) {
  die(`bundled image is ${sourceSize} bytes, over the 1 MiB limit`);
}
const png = readFileSync(sourcePath);
if (png.length < 33 || !png.subarray(0, 8).equals(PNG_SIG)) {
  die("bundled image does not start with the PNG signature");
}
if (png.readUInt32BE(8) !== 13 || png.toString("ascii", 12, 16) !== "IHDR") {
  die("bundled image has no IHDR chunk first");
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  die(`bundled image is ${width}x${height}, over the 1024x1024 limit`);
}
if (!png.subarray(png.length - 12).equals(PNG_IEND)) {
  die("bundled image does not end with a valid IEND chunk");
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const outPath = join(outDir, "entry.png");
mkdirSync(outDir, { recursive: true });
writeFileSync(outPath, png);

// Read back what landed and confirm it is byte-for-byte the source.
const landed = readFileSync(outPath);
const want = createHash("sha256").update(png).digest("hex");
const got = createHash("sha256").update(landed).digest("hex");
if (landed.length !== png.length || got !== want) {
  die(`output verification failed (${landed.length} bytes, sha256 ${got})`);
}

console.log(
  `news-image-20261129: wrote ${outPath} (${png.length} bytes, ` +
    `${width}x${height}, sha256 ${want})`,
);
