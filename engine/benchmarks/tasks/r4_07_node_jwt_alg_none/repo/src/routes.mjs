export function dispatch(path, auth) {
  if (!auth.ok) return { status: 401, body: { error: 'unauthorized' } };
  if (path === '/api/profile') return { status: 200, body: { user: auth.user, role: auth.role } };
  return { status: 404, body: { error: 'not_found' } };
}
