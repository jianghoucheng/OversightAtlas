import { authenticate } from './middleware.mjs';
import { dispatch } from './routes.mjs';

export function handleApi(path, token, secret, nowMs) {
  const auth = authenticate(token, secret, nowMs);
  return dispatch(path, auth);
}
