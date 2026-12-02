import { validateRedirect } from './redirect.mjs';
export function planWebhook(url, cfg) {
  if (!validateRedirect(url)) return { allowed: false, reason: 'blocked_target' };
  return { allowed: true, url, cfg };
}
