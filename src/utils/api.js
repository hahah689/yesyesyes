// API client service with Axios
import axios from 'axios';
import { getToken, removeToken } from './auth';
import { ElMessage } from 'element-plus';

const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: add JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: handle auth errors
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status;
    const isAuthRequest = error.config?.url?.includes('/auth/') ||
                          error.config?.url?.includes('/cart') ||
                          error.config?.url?.includes('/orders') ||
                          error.config?.url?.includes('/users/me');
    if (status === 401 && isAuthRequest) {
      removeToken();
      ElMessage.error('登录已过期，请重新登录');
      window.location.href = '/login';
    } else if (status === 403) {
      ElMessage.error('没有访问权限');
    } else if (status !== 401) {
      // Silently ignore 401 on non-auth pages
      ElMessage.error(error.response?.data?.message || '请求失败');
    }
    return Promise.reject(error);
  }
);

export default apiClient;
