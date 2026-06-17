import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api';

const client = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to every request
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Auto-refresh token on 401
client.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refresh = localStorage.getItem('refresh_token');
        const res = await axios.post(`${API_BASE}/auth/refresh/`, { refresh });
        localStorage.setItem('access_token', res.data.access);
        original.headers.Authorization = `Bearer ${res.data.access}`;
        return client(original);
      } catch {
        localStorage.clear();
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// ── Auth ──────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) => client.post('/users/register/', data),
  login: (data) => client.post('/users/login/', data),
  getProfile: () => client.get('/users/profile/'),
  updateProfile: (data) => client.put('/users/profile/', data),
};

// ── Chat ──────────────────────────────────────────────────────────────────────
export const chatAPI = {
  getSessions: () => client.get('/chat/sessions/'),
  createSession: (title) => client.post('/chat/sessions/', { title }),
  getSession: (id) => client.get(`/chat/sessions/${id}/`),
  deleteSession: (id) => client.delete(`/chat/sessions/${id}/`),
  sendMessage: (message, session_id, language = 'en') =>
    client.post('/chat/send/', { message, session_id, language }),
};

// ── Documents ─────────────────────────────────────────────────────────────────
export const documentAPI = {
  list: () => client.get('/documents/'),
  upload: (formData) =>
    client.post('/documents/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  delete: (id) => client.delete(`/documents/${id}/`),
};

export default client;
