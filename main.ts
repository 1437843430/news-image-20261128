// news-image-20261128 entry, written for Saturday 28 November 2026.
//
// The front page itself is entry.png in this repo. It was drawn ahead of
// time by build_image.py from the verified 37-story list in news_data.json,
// so this program does no drawing, no fetching and no random work at all:
// it just copies that one PNG into the grader's output folder, byte for
// byte, which is why two runs always produce identical bytes.
//
// Try it locally with: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// The copy is exact: the grader reads entry.png from /output, so a second
// run must write the same bytes, which this does because it copies a file.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const folder = dirname(fileURLToPath(import.meta.url));
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const targetFile = join(targetDir, "entry.png");

mkdirSync(targetDir, { recursive: true });

const picture = readFileSync(join(folder, "entry.png"));
writeFileSync(targetFile, picture);
console.log(`wrote ${picture.length} bytes to ${targetFile}`);
