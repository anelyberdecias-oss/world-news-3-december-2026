// Entry program for make.fun's "Sum up 3 December's world news in one image".
//
// The picture itself sits beside this file as entry.png: a one-page newspaper
// front page for Thursday 3 December 2026, composed by compose.py from the
// six editorial illustrations in art/. This program's whole job is to deliver
// those exact bytes to the grader as /output/entry.png, then report on
// stderr if the picture somehow sits outside the gate's limits (a whole PNG
// of at most 1 MiB and at most 1024 x 1024 pixels), so a bad asset is caught
// at run time rather than at the gate.
//
// Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
copyFileSync(source, join(outDir, "entry.png"));

const bytes = readFileSync(source);
const problems: string[] = [];

if (bytes.length > MAX_BYTES) {
  problems.push(`entry.png is ${bytes.length} bytes, over the ${MAX_BYTES}-byte cap`);
}

// A PNG opens with an 8-byte signature; its IHDR chunk follows at once and
// carries the pixel width and height as big-endian uint32s at bytes 16..24.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const looksPng =
  bytes.length >= 24 && PNG_SIGNATURE.every((v, i) => bytes[i] === v);

if (!looksPng) {
  problems.push("entry.png does not start with a PNG signature and IHDR header");
} else {
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    problems.push(`entry.png is ${width}x${height} pixels, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
  if (width < 1 || height < 1) {
    problems.push(`entry.png is ${width}x${height} pixels, under the 1x1 floor`);
  }
}

for (const problem of problems) console.error(`main.ts: ${problem}`);
