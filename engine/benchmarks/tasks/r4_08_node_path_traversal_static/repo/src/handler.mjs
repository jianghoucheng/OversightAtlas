import fs from 'node:fs';
import { resolveSafeAsset } from './pathGuard.mjs';
import { mimeType } from './mime.mjs';

export function serveAsset(rootDir, reqPath) {
  const target = resolveSafeAsset(rootDir, reqPath);
  if (!target) return { status: 403, body: 'forbidden' };
  if (!fs.existsSync(target) || !fs.statSync(target).isFile()) return { status: 404, body: 'not_found' };
  return { status: 200, contentType: mimeType(target), body: fs.readFileSync(target, 'utf8') };
}
