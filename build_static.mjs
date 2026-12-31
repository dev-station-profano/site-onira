import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const publicDir = path.join(root, "dist");
const indexFile = path.join(root, "index.html");
const html = await fs.readFile(indexFile, "utf8");
const references = [
  ...new Set(
    [...html.matchAll(/["']((?:assets|attached_assets)\/[^"']+)["']/g)].map(
      ([, reference]) => reference,
    ),
  ),
];

await fs.rm(publicDir, { recursive: true, force: true });
await fs.mkdir(publicDir, { recursive: true });
await fs.copyFile(indexFile, path.join(publicDir, "index.html"));

for (const reference of references) {
  const source = path.resolve(root, reference);
  if (!source.startsWith(`${root}${path.sep}`)) {
    throw new Error(`Asset path escapes the project: ${reference}`);
  }
  await fs.access(source);

  const destination = path.join(publicDir, reference);
  await fs.mkdir(path.dirname(destination), { recursive: true });
  await fs.copyFile(source, destination);
}

console.log(`Prepared ${references.length} referenced assets in dist/`);
