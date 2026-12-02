import crypto from 'node:crypto';

export function b64urlEncode(buf) {
  return Buffer.from(buf).toString('base64url');
}

export function hmacSha256(secret, data) {
  return crypto.createHmac('sha256', secret).update(data).digest('base64url');
}

export function timingSafeEqualStr(a, b) {
  const ba = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  if (ba.length !== bb.length) return false;
  return crypto.timingSafeEqual(ba, bb);
}
