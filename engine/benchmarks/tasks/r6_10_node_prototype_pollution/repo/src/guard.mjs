export const FORBIDDEN_KEYS = new Set(['__proto__', 'constructor', 'prototype']);
export function isSafeKey(k) { return !FORBIDDEN_KEYS.has(k); }
