// news-image-20261128 entry.
//
// The finished front page is entry.png, drawn by build_image.py from the
// verified story list in news_data.json. This program just carries it to
// the grader's output directory, byte for byte: no network, no randomness,
// so two runs write identical bytes.
//
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outFile = join(outDir, "entry.png");

if (!existsSync(outDir)) {
  mkdirSync(outDir, { recursive: true });
}

const bytes = readFileSync(join(here, "entry.png"));
writeFileSync(outFile, bytes);
console.log(`wrote ${bytes.length} bytes to ${outFile}`);
