// news-image-20261205 — "The World in One Day — 5 December 2026"
//
// A one-page newspaper front page that sums up 5 December 2026 in a single
// 1024x1024 image. The picture itself is drawn once, ahead of time, by
// draw.py (PIL): this program only delivers the finished entry.png to the
// grader's output directory. Node 22, standard library only.
//
// How the day's news was chosen for one page:
//   - Lead story, top of the page: a US F-16 goes down near the Strait of
//     Hormuz and a drone boat pulls the pilot from the sea alive — the most
//     dramatic rescue of the day, so it gets the big panel and the jet art.
//   - Six panels below it, two columns by three rows, one story each:
//     Bolton jailed (Washington), riots in Papua (Indonesia), the Kyiv
//     shopping-mall strike, life sentences in the Abby Choi murder case
//     (Hong Kong), the blast at Russia's Sarov nuclear-weapons centre,
//     and the EU's ~EUR 1.8bn for Ukraine's air defences (Brussels).
//   - Footer strip, three briefs that did not earn a panel: the M6.4 quake
//     off Fiji, Gonzalez returning to Venezuela, and the Gaza floods.
//   Seven stories plus three briefs: everything on the page happened or was
//   first reported on 5 December 2026, in some time zone.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

// ---- the entry and the gate's limits (reference/gate.json) ----

const ENTRY_NAME = 'entry.png';
const DEFAULT_OUTPUT_DIR = '/output';
const MAX_BYTES = 1024 * 1024; // gate cap: 1 MiB for the whole picture
const MAX_SIDE = 1024; // gate cap: at most 1024 px on either side
const HEAD_READ_LIMIT = 4 * 1024 * 1024; // how much of the file the size probe reads
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]; // every PNG starts with these 8 bytes

// ---- delivery: copy the finished picture to the output directory ----

/** The entry.png sitting beside this file. */
function entryFile(): URL {
  return new URL(`./${ENTRY_NAME}`, import.meta.url);
}

/** Where the grader looks: MAKEFUN_OUTPUT_DIR, or /output inside its container. */
function outputDir(): string {
  return process.env.MAKEFUN_OUTPUT_DIR ?? DEFAULT_OUTPUT_DIR;
}

function deliver(): void {
  copyFileSync(entryFile(), join(outputDir(), ENTRY_NAME));
}

deliver();

// The gate refuses a picture past its limits — not this program, which copies
// it either way. These checks only name, on stderr, each limit entry.png is
// past, so a local run surfaces the problem before you submit.
for (const line of gateComplaints(entryFile())) console.error(line);

// ---- gate self-check: read the picture's size and compare with the limits ----

/** The file's last path segment, for messages. */
function fileName(file: URL): string {
  return file.pathname.slice(file.pathname.lastIndexOf('/') + 1);
}

/** Thousands-separated count, e.g. 119,673. */
function grouped(n: number): string {
  return n.toLocaleString('en-US');
}

/** Big-endian 16-bit value at `at`, and 32-bit likewise. */
function u16(b: Uint8Array, at: number): number {
  return (b[at]! << 8) | b[at + 1]!;
}
function u32(b: Uint8Array, at: number): number {
  return ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
}

/** Four ASCII bytes at `at` as a string, e.g. the PNG chunk type 'IHDR'. */
function fourCC(b: Uint8Array, at: number): string {
  return String.fromCharCode(b[at]!, b[at + 1]!, b[at + 2]!, b[at + 3]!);
}

/** The file's total size plus its first bytes (capped), for the size probe. */
function readHead(file: URL): { bytes: number; head: Buffer } {
  const fd = openSync(file, 'r');
  try {
    const bytes = fstatSync(fd).size;
    const head = Buffer.alloc(Math.min(bytes, HEAD_READ_LIMIT));
    return { bytes, head: head.subarray(0, readSync(fd, head, 0, head.length, 0)) };
  } finally {
    closeSync(fd);
  }
}

/** Width and height from a PNG's IHDR chunk, or null when these bytes are not a PNG. */
function pngSize(head: Uint8Array): { width: number; height: number } | null {
  if (head.length < 24) return null;
  if (!PNG_MAGIC.every((v, i) => head[i] === v)) return null;
  if (fourCC(head, 12) !== 'IHDR') return null;
  return { width: u32(head, 16), height: u32(head, 20) };
}

/** Markers that stand alone, with no length field after them. */
function isStandaloneMarker(m: number): boolean {
  return m === 0x01 || (m >= 0xd0 && m <= 0xd8);
}

/** Markers that open a frame header (SOF0..SOF15, except DHT, JPG, DAC). */
function isFrameMarker(m: number): boolean {
  return m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc;
}

/**
 * Width and height from a JPEG's first frame header, or null when these bytes
 * are not a JPEG, or no frame header appears before the scan data starts.
 */
function jpegSize(head: Uint8Array): { width: number; height: number } | null {
  if (head.length < 3 || head[0] !== 0xff || head[1] !== 0xd8 || head[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= head.length && head[at] === 0xff) {
    const marker = head[at + 1]!;
    if (marker === 0xff) at += 1; // padding byte, not a marker
    else if (isStandaloneMarker(marker)) at += 2;
    else if (isFrameMarker(marker)) return { width: u16(head, at + 7), height: u16(head, at + 5) };
    else if (marker === 0xd9 || marker === 0xda) return null; // end of image / start of scan
    else at += 2 + u16(head, at + 2); // skip this segment by its length
  }
  return null;
}

/** A PNG's or JPEG's pixel size from its first bytes, or null when neither. */
function imageSize(head: Uint8Array): { width: number; height: number } | null {
  return pngSize(head) ?? jpegSize(head);
}

/**
 * Each gate limit the picture at `file` is past, one line each, under a line
 * naming the picture: its bytes, its pixel size, or that it is no PNG or JPEG
 * whose size can be read. Empty when the picture is within every limit. The
 * gate checks the whole file besides (every PNG chunk, the JPEG's segments),
 * so passing here is no promise — only a local early warning.
 */
function gateComplaints(file: URL): string[] {
  const { bytes, head } = readHead(file);
  const name = fileName(file);
  const size = imageSize(head);
  const problems: string[] = [];
  if (bytes > MAX_BYTES) problems.push(`too big: ${name} is ${grouped(bytes)} bytes (gate allows ${grouped(MAX_BYTES)})`);
  if (size === null) {
    problems.push(`unreadable: ${name} is neither a PNG nor a JPEG whose size can be read from its first bytes`);
  } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    problems.push(`too large: ${name} is ${size.width}x${size.height} pixels (gate allows ${MAX_SIDE}x${MAX_SIDE})`);
  } else if (size.width < 1 || size.height < 1) {
    problems.push(`empty: ${name} is ${size.width}x${size.height} pixels (minimum 1x1)`);
  }
  if (problems.length === 0) return [];
  const facts = size === null ? `${grouped(bytes)} bytes` : `${grouped(bytes)} bytes, ${size.width}x${size.height} pixels`;
  const count = problems.length === 1 ? '1 reason' : `${problems.length} reasons`;
  return [
    `main.ts: copied ${name} (${facts}), but the gate would refuse it (${count}):`,
    ...problems.map((line) => `  ${line}`),
  ];
}
