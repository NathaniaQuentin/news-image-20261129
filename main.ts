// Entry point for the news-image-20261129 bounty.
//
// The finished image is already in this repository as news.png, drawn
// earlier from the day's verified stories. This program does nothing but
// carry that file, unchanged, into the grading output directory as
// entry.png, after checking the file is a well-formed PNG of the right
// size. It never runs any other program and never touches the network.
//
// Rules it follows:
//  - Node 22, standard library only, no network.
//  - Deterministic: the bytes written are exactly the bytes committed.
//  - Bind-mount safe: the output directory is created when missing and
//    nothing inside it is ever deleted, so files the grader pre-placed
//    there are left alone and the run still exits 0.
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "news.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const MAX_BYTES = 1048576; // 1 MiB
const MAX_SIDE = 1024;

// The eight-byte magic every PNG file starts with.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
// The twelve-byte trailer every PNG file ends with: an empty IEND chunk.
const PNG_TRAILER = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function fail(message) {
  console.error(message);
  process.exit(1);
}

let data;
try {
  data = readFileSync(source);
} catch (error) {
  fail(`cannot read ${source}: ${error.message}`);
}

if (data.length === 0) {
  fail(`${source} is empty`);
}
if (data.length > MAX_BYTES) {
  fail(`${source} is ${data.length} bytes, over the 1 MiB limit`);
}
if (data.length < PNG_MAGIC.length + 25 + PNG_TRAILER.length) {
  fail(`${source} is too short to be a PNG image`);
}
if (!data.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC)) {
  fail(`${source} does not start with the PNG signature`);
}

// The first chunk must be IHDR: 4-byte length 13, then the letters IHDR,
// then width and height as big-endian 32-bit values.
const firstLength = data.readUInt32BE(PNG_MAGIC.length);
const firstType = data.subarray(12, 16).toString("ascii");
if (firstLength !== 13 || firstType !== "IHDR") {
  fail(`${source} does not start with an IHDR chunk`);
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width === 0 || height === 0) {
  fail(`${source} has zero width or height`);
}
if (width > MAX_SIDE || height > MAX_SIDE) {
  fail(`${source} is ${width}x${height}, over the 1024x1024 limit`);
}
if (!data.subarray(data.length - PNG_TRAILER.length).equals(PNG_TRAILER)) {
  fail(`${source} does not end with a valid IEND chunk`);
}

const digest = createHash("sha256").update(data).digest("hex");

mkdirSync(outDir, { recursive: true });
try {
  writeFileSync(target, data);
} catch (error) {
  fail(`cannot write ${target}: ${error.message}`);
}

// Read the copy back and make sure it is byte-for-byte the same file.
const written = readFileSync(target);
const writtenDigest = createHash("sha256").update(written).digest("hex");
if (writtenDigest !== digest) {
  fail(`${target} does not match ${source} after writing`);
}
if (statSync(target).size !== data.length) {
  fail(`${target} has an unexpected size after writing`);
}

console.log(
  `wrote ${target} (${data.length} bytes, ${width}x${height}, sha256 ${digest})`,
);
