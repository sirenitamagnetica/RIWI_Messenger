const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const TOKENS_KEY = "riwi_tokens";

export function getStoredTokens() {
  const raw = localStorage.getItem(TOKENS_KEY);
  return raw ? JSON.parse(raw) : null;
}

export function storeTokens(tokens) {
  localStorage.setItem(TOKENS_KEY, JSON.stringify(tokens));
}

export function clearTokens() {
  localStorage.removeItem(TOKENS_KEY);
}

class ApiError extends Error {
  constructor(status, body) {
    super(body?.error?.message || `Error HTTP ${status}`);
    this.status = status;
    this.code = body?.error?.code;
    this.correlationId = body?.error?.correlation_id;
  }
}

let refreshPromise = null;

async function doRefresh() {
  const tokens = getStoredTokens();
  if (!tokens?.refresh_token) throw new ApiError(401, null);

  const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: tokens.refresh_token }),
  });

  if (!res.ok) {
    clearTokens();
    throw new ApiError(res.status, await res.json().catch(() => null));
  }

  const newTokens = await res.json();
  storeTokens(newTokens);
  return newTokens;
}

async function request(path, { method = "GET", body, auth = true, retry = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const tokens = getStoredTokens();
    if (tokens?.access_token) headers.Authorization = `Bearer ${tokens.access_token}`;
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth && retry) {
    if (!refreshPromise) refreshPromise = doRefresh().finally(() => (refreshPromise = null));
    try {
      await refreshPromise;
    } catch {
      throw new ApiError(401, null);
    }
    return request(path, { method, body, auth, retry: false });
  }

  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

export const api = {
  get: (path) => request(path),
  post: (path, body, opts) => request(path, { method: "POST", body, ...opts }),
  patch: (path, body) => request(path, { method: "PATCH", body }),
  put: (path, body) => request(path, { method: "PUT", body }),
  del: (path) => request(path, { method: "DELETE" }),
  baseUrl: API_BASE_URL,
};

export { ApiError };
