// Empty = same origin (nginx proxies /api to backend in prod)
const API_URL = import.meta.env.VITE_API_URL || '';

function getToken() {
  return localStorage.getItem('token');
}

function setToken(token) {
  localStorage.setItem('token', token);
}

function clearToken() {
  localStorage.removeItem('token');
}

async function request(path, options = {}) {
  const headers = { ...options.headers };
  const token = getToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const base = API_URL || (typeof window !== 'undefined' ? window.location.origin : 'http://localhost:8000');
  const res = await fetch(`${base}${path}`, { ...options, headers });
  if (res.status === 401) {
    clearToken();
    window.location.href = '/login';
    throw new Error('Unauthorized');
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || err.message || 'Request failed');
  }
  return res.json();
}

export const api = {
  login: (username, password) =>
    request('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    }),
  logout: () => {
    clearToken();
  },
  getLogs: (params = {}) => {
    const clean = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')
    );
    const q = new URLSearchParams(clean).toString();
    return request(`/api/logs?${q}`);
  },
  getStats: () => request('/api/dashboard/stats'),
  getAlertRules: () => request('/api/alerts/rules'),
  getAlertFirings: (limit = 50) => request(`/api/alerts/firing?limit=${limit}`),
  triggerAlertCheck: () => request('/api/alerts/check', { method: 'POST' }),
};

export { getToken, setToken, clearToken };
