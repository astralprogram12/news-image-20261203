// news-image-20261203 — entrypoint (pass 2: chunk-CRC + dimension + copy
// self-check on top of the pass-1 core reader/writer).
//
// Reads the bundled editorial image (entry.png, built by scripts/compose.py)
// and writes it deterministically to ${MAKEFUN_OUTPUT_DIR}/entry.png.
// Node 22 stdlib only. No network, no wall clock, no environment reads
// other than MAKEFUN_OUTPUT_DIR. The output is byte-identical on every run:
// the same input bytes are copied verbatim, so two executions write the
// same bytes (determinism required by the competition rules).
import { createHash } from 'node:crypto';
import { copyFileSync, mkdirSync, readFileSync, renameSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, 'entry.png');

const outDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
mkdirSync(outDir, { recursive: true });

// CRC-32 (IEEE 802.3) table, built once at module load.
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c = CRC_TABLE[(c ^ buf[i]!) & 0xff]! ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// Validate the PNG magic before anything else: the gate reads only these
// bytes, so a non-PNG input must fail loudly instead of an invalid entry.
const buf = readFileSync(SRC);
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (buf.length < 8 || !buf.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error('entry.png is not a PNG (bad magic)');
}
if (buf.length > 1048576) {
  throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB cap`);
}

// Walk every PNG chunk: length + type + data + CRC must be well-formed,
// the CRC of each chunk must verify, IHDR must come first with dimensions
// inside the 1024x1024 cap, IEND must be present, and nothing may follow it.
let off = 8;
let seenIhdr = false;
let seenIend = false;
let width = 0;
let height = 0;
while (off + 8 <= buf.length) {
  const len = buf.readUInt32BE(off);
  const type = buf.subarray(off + 4, off + 8).toString('latin1');
  const dataStart = off + 8;
  const dataEnd = dataStart + len;
  if (dataEnd + 4 > buf.length) {
    throw new Error(`PNG chunk ${type} overruns the file`);
  }
  const storedCrc = buf.readUInt32BE(dataEnd);
  const computedCrc = crc32(buf.subarray(off + 4, dataEnd));
  if (storedCrc !== computedCrc) {
    throw new Error(`PNG chunk ${type} fails CRC`);
  }
  if (!seenIhdr) {
    if (type !== 'IHDR' || len !== 13) {
      throw new Error('PNG first chunk is not a 13-byte IHDR');
    }
    width = buf.readUInt32BE(dataStart);
    height = buf.readUInt32BE(dataStart + 4);
    if (width > 1024 || height > 1024 || width === 0 || height === 0) {
      throw new Error(`PNG dimensions ${width}x${height} exceed the 1024x1024 cap`);
    }
    seenIhdr = true;
  }
  if (type === 'IEND') {
    seenIend = true;
    off = dataEnd + 4;
    break;
  }
  off = dataEnd + 4;
}
if (!seenIhdr || !seenIend) {
  throw new Error('PNG is missing IHDR or IEND');
}
if (off !== buf.length) {
  throw new Error('PNG has trailing garbage after IEND');
}

// Atomic write: copy to a temp file in the same directory, then rename,
// so a reader never sees a half-written entry.png.
const dst = join(outDir, 'entry.png');
const tmp = dst + '.tmp';
copyFileSync(SRC, tmp);
renameSync(tmp, dst);

// SHA-256 self-check: the bytes written must hash exactly like the bytes
// read, proving the copy is faithful.
const srcHash = createHash('sha256').update(buf).digest('hex');
const writtenHash = createHash('sha256').update(readFileSync(dst)).digest('hex');
if (srcHash !== writtenHash) {
  throw new Error('entry.png copy failed SHA-256 self-check');
}
