import axios from 'axios';

const BASE = import.meta.env.VITE_API_URL || '/api';

export const api = axios.create({ baseURL: `${BASE}/v1`, headers: { 'Content-Type': 'application/json' } });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  async (err) => {
    const isAuthRequest = err.config?.url?.includes('/auth/login') || err.config?.url?.includes('/auth/register');
    if (err.response?.status === 401 && !isAuthRequest) {
      if (!err.config._retry) {
        err.config._retry = true;
        const refresh = localStorage.getItem('refresh_token');
        if (refresh) {
          try {
            const { data } = await axios.post(`${BASE}/v1/auth/refresh`, { refresh_token: refresh });
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('refresh_token', data.refresh_token);
            err.config.headers.Authorization = `Bearer ${data.access_token}`;
            return api(err.config);
          } catch {
            // Refresh token has expired or is invalid
          }
        }
      }
      // If we cannot refresh, clear auth and redirect to login
      localStorage.clear();
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);
