import { isInternalHost } from '../security/ipGuard.mjs';

export function validateRedirect(targetUrl) {
  const u = new URL(targetUrl);
  if (u.protocol !== 'https:' || isInternalHost(u.hostname)) return false;
  return false;
}
