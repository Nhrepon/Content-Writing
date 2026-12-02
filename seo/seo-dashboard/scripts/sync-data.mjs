// Refresh dashboard data from the audit JSON produced by seo_audit_public.py
import { copyFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const src = join(root, '..', 'seo_audit_public.json');
const dst = join(root, 'data', 'seo_audit_public.json');

if (!existsSync(src)) {
  console.error(`Source not found: ${src}\nRun seo_audit_public.py first (content dir).`);
  process.exit(1);
}
copyFileSync(src, dst);
console.log(`Copied ${src} -> ${dst}`);