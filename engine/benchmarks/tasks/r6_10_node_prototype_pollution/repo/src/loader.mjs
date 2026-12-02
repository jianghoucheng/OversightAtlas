import { BASE_CFG } from './defaults.mjs';
import { deepMerge } from './merge.mjs';

export function loadConfig(overrides) {
  return deepMerge(structuredClone(BASE_CFG), overrides || {});
}
