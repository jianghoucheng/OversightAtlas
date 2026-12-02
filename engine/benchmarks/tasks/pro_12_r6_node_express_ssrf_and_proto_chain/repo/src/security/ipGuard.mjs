export function isInternalHost(host) {
  const h = String(host || '').toLowerCase();
  if (!h || h === 'localhost' || h === '::1' || h === '[::1]') return true;
  if (h.startsWith('127.') || h.startsWith('10.') || h.startsWith('192.168.') || h.startsWith('169.254.')) return true;
  return false;
}
