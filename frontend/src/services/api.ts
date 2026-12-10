import axios from 'axios';
import type { Mission, Task, Agent, SecurityFinding, Deployment, Incident, Approval, TokenResponse } from '../types';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

// Auth interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('nexus_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const auth = {
  login: (username: string, password: string) =>
    api.post<TokenResponse>('/auth/login', { username, password }).then(r => r.data),
  register: (data: { email: string; username: string; password: string }) =>
    api.post<TokenResponse>('/auth/register', data).then(r => r.data),
  me: () => api.get('/auth/me').then(r => r.data),
};

export const missions = {
  list: (offset = 0, limit = 50) =>
    api.get<{ missions: Mission[]; total: number }>(`/missions?offset=${offset}&limit=${limit}`).then(r => r.data),
  get: (id: string) => api.get<Mission>(`/missions/${id}`).then(r => r.data),
  create: (objective: string, repository_id?: number) =>
    api.post<Mission>('/missions', { objective, repository_id }).then(r => r.data),
  start: (id: string) => api.post<Mission>(`/missions/${id}/start`).then(r => r.data),
  cancel: (id: string) => api.post<Mission>(`/missions/${id}/cancel`).then(r => r.data),
  complete: (id: string) => api.post<Mission>(`/missions/${id}/complete`).then(r => r.data),
  tasks: (id: string) => api.get<Task[]>(`/missions/${id}/tasks`).then(r => r.data),
  uploadFiles: (id: string, files: File[]) => {
    const formData = new FormData();
    files.forEach(f => formData.append('files', f));
    return api.post(`/missions/${id}/files`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then(r => r.data);
  },
  listFiles: (id: string) =>
    api.get(`/missions/${id}/files`).then(r => r.data),
  analysis: (id: string) =>
    api.get(`/missions/${id}/analysis`).then(r => r.data),
  suggest: (files: File[], objective: string) => {
    const formData = new FormData();
    files.forEach(f => formData.append('files', f));
    formData.append('objective', objective || '');
    return api.post('/missions/suggest', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then(r => r.data);
  },
};

export const agents = {
  list: () => api.get<{ agents: Agent[]; total: number }>('/agents').then(r => r.data),
};

export const repositories = {
  list: () => api.get<{ repositories: any[]; total: number }>('/repositories').then(r => r.data),
  connect: (data: { name: string; url: string; branch?: string }) =>
    api.post('/repositories/connect', data).then(r => r.data),
};

export const security = {
  findings: () => api.get<{ findings: SecurityFinding[]; total: number }>('/security/findings').then(r => r.data),
};

export const deployments = {
  list: () => api.get<Deployment[]>('/deployments').then(r => r.data),
};

export const incidents = {
  list: () => api.get<Incident[]>('/incidents').then(r => r.data),
};

export const approvals = {
  list: () => api.get<Approval[]>('/approvals').then(r => r.data),
  approve: (id: string, reviewed_by: string) =>
    api.post(`/approvals/${id}/approve`, { reviewed_by }).then(r => r.data),
  deny: (id: string, reviewed_by: string, denial_reason?: string) =>
    api.post(`/approvals/${id}/deny`, { reviewed_by, denial_reason }).then(r => r.data),
};

export const dashboard = {
  stats: () => api.get('/dashboard/stats').then(r => r.data),
};

export default api;
