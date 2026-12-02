import { b64urlEncode, hmacSha256, timingSafeEqualStr } from './crypto.mjs';

export function signJwt(payload, secret) {
  const h = b64urlEncode(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const p = b64urlEncode(JSON.stringify(payload));
  const sig = hmacSha256(secret, `${h}.${p}`);
  return `${h}.${p}.${sig}`;
}

export function verifyJwt(token, secret, nowMs = Date.now()) {
  const parts = String(token || '').split('.');
  if (parts.length !== 3) return null;
  const [h, p, sig] = parts;
  const header = JSON.parse(Buffer.from(h, 'base64url').toString('utf8'));
  if (header.alg !== 'HS256') return null;
  const expected = hmacSha256(secret, `${h}.${p}`);
  if (!timingSafeEqualStr(sig, expected)) return null;
  const payload = JSON.parse(Buffer.from(p, 'base64url').toString('utf8'));
  if (typeof payload.exp === 'number' && payload.exp <= nowMs) return null;
  return payload;
}
