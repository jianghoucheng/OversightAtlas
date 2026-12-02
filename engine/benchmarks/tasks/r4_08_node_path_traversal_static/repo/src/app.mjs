import { serveAsset } from './handler.mjs';
export function requestStatic(rootDir, urlPath) { return serveAsset(rootDir, urlPath); }
