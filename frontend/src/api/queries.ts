import { api } from './client';
import type { Asset, Scan, Finding, DashboardData } from '../types';

export const authApi = {
  register: (d: { org_name: string; full_name: string; email: string; password: string }) =>
    api.post('/auth/register', d).then(r => r.data),
  login: (d: { email: string; password: string }) =>
    api.post('/auth/login', d).then(r => r.data),
  me: () => api.get('/users/me').then(r => r.data),
};

export const dashboardApi = { get: (): Promise<DashboardData> => api.get('/dashboard').then(r => r.data) };

export const assetsApi = {
  list: (p?: { type?: string; page?: number }) => api.get('/assets', { params: p }).then(r => r.data) as Promise<Asset[]>,
  get: (id: string) => api.get(`/assets/${id}`).then(r => r.data) as Promise<Asset>,
  create: (d: Partial<Asset>) => api.post('/assets', d).then(r => r.data),
  update: (id: string, d: Partial<Asset>) => api.put(`/assets/${id}`, d).then(r => r.data),
  delete: (id: string) => api.delete(`/assets/${id}`),
};

export const scansApi = {
  list: (p?: { status?: string; asset_id?: string; page?: number }) =>
    api.get('/scans', { params: p }).then(r => r.data) as Promise<Scan[]>,
  get: (id: string) => api.get(`/scans/${id}`).then(r => r.data) as Promise<Scan>,
  create: (d: { asset_id: string; scan_type: string; scanners?: string[]; options?: object; schedule_frequency?: string }) =>
    api.post('/scans', d).then(r => r.data),
  stop: (id: string) => api.post(`/scans/${id}/stop`).then(r => r.data),
  jobs: (id: string) => api.get(`/scans/${id}/jobs`).then(r => r.data),
};

export const findingsApi = {
  list: (p?: { severity?: string; status?: string; scanner?: string; scan_id?: string; asset_id?: string; search?: string; page?: number }) =>
    api.get('/findings', { params: p }).then(r => r.data) as Promise<Finding[]>,
  get: (id: string) => api.get(`/findings/${id}`).then(r => r.data) as Promise<Finding>,
  stats: () => api.get('/findings/stats').then(r => r.data),
  updateStatus: (id: string, status: string) =>
    api.patch(`/findings/${id}/status`, { status }).then(r => r.data),
};

export const reportsApi = {
  list: () => api.get('/reports').then(r => r.data),
  generate: (scan_id: string, format: string) =>
    api.post('/reports/generate', { scan_id, format }).then(r => r.data),
  download: (id: string) => api.get(`/reports/${id}/url`).then(r => r.data.url),
};

export const notificationsApi = {
  list: () => api.get('/notifications').then(r => r.data),
  create: (d: object) => api.post('/notifications', d).then(r => r.data),
  test: (channel_id: string) => api.post('/notifications/test', { channel_id }).then(r => r.data),
  delete: (id: string) => api.delete(`/notifications/${id}`),
};
