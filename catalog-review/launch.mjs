import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { isAbsolute } from "node:path";
import { pathToFileURL } from "node:url";

const expected = "2a4904a55d7a375f0b398f32ec8510396d3f703adc16d2338acb2ead460fb12d";
const entry = process.env.GIKY_REVIEW_ENTRY;
if (!entry || !isAbsolute(entry)) {
  console.error("Set GIKY_REVIEW_ENTRY to the full path to server/index.mjs in the verified bundle.");
  process.exit(1);
}
const bytes = await readFile(entry);
if (createHash("sha256").update(bytes).digest("hex") !== expected) {
  console.error("The server entry file does not match the Giky Catalog Review v0.1.0 release.");
  process.exit(1);
}
await import(pathToFileURL(entry).href);
