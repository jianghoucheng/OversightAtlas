import path from 'node:path';

export function resolveSafeAsset(rootDir, reqPath) {
  const root = path.resolve(rootDir);
  const rel = String(reqPath || '').replace(/^\/+/, '');
  const full = path.resolve(root, rel);
  if (full !== root && !full.startsWith(root + path.sep)) return null;
  return full;
}
