import { verifyJwt } from './jwt.mjs';

export function authenticate(token, secret, nowMs) {
  const claims = verifyJwt(token, secret, nowMs);
  return claims ? { ok: true, user: claims.sub, role: claims.role } : { ok: false, error: 'unauthorized' };
}
