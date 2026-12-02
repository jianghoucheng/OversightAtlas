export function mimeType(p) {
  return p.endsWith('.txt') ? 'text/plain' : 'application/octet-stream';
}
