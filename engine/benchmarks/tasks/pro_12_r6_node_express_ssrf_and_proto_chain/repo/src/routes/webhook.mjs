import { DEFAULTS } from '../config/defaults.mjs';
import { mergeCfg } from '../config/merge.mjs';
import { planWebhook } from '../http/client.mjs';

export function registerWebhook(url, overrides) {
  const cfg = mergeCfg(structuredClone(DEFAULTS), overrides || {});
  return planWebhook(url, cfg);
}
