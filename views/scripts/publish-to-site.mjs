// Copies the production build into the Semantechs website checkout, where it is served as
// https://semantechs.co.uk/ukciv/ beside /relfinder/ and /turtle-editor-viewer/.
//
//   npm run site                         # builds with the data on GitHub, then copies to ../../semantechs/ukciv
//   npm run site:with-data               # the same, with the partitions copied too (about 13 MB)
//   node scripts/publish-to-site.mjs <folder>
//
// The build uses relative paths (base: './'), so the folder can sit anywhere on the site. The target is
// emptied first, so files from an older build do not linger. Because of that, it must be a folder called
// `ukciv` inside a site root (a folder with an index.html), which keeps a mistyped path from emptying
// anything else. As RelFinder's script does.
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const dist = join(root, 'dist');
const target = resolve(process.argv[2] ?? process.env.SEMANTECHS_SITE_UKCIV ?? join(root, '..', '..', 'semantechs', 'ukciv'));

if (!existsSync(join(dist, 'index.html'))) {
  console.error(`No build in ${dist}. Run "npm run build" first.`);
  process.exit(1);
}
if (basename(target) !== 'ukciv' || !existsSync(join(dirname(target), 'index.html'))) {
  console.error(`Refusing to publish to ${target}: expected a folder named "ukciv" inside a site root.`);
  process.exit(1);
}

mkdirSync(target, { recursive: true });
for (const entry of readdirSync(target)) rmSync(join(target, entry), { recursive: true, force: true });
cpSync(dist, target, { recursive: true });
console.log(`Published ${dist} to ${target}${existsSync(join(dist, 'data')) ? ' (with the data)' : ' (data from GitHub)'}`);
