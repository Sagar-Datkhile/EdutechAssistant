import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (userData) => api.post('/auth/register', userData),
  login: (credentials) => api.post('/auth/login', credentials),
  logout: () => api.post('/auth/logout'),
  getProfile: () => api.get('/auth/profile'),
  getOnlineStudents: () => api.get('/auth/online-students'),
};

// Exam API
export const examAPI = {
  createExam: (examData) => api.post('/exams/create', examData),
  assignExam: (assignmentData) => api.post('/exams/assign', assignmentData),
  getMyExams: () => api.get('/exams/my-exams'),
  getExamDetails: (examId) => api.get(`/exams/${examId}`),
  startExam: (examId) => api.post(`/exams/${examId}/start`),
};

// Answer API
export const answerAPI = {
  submitAnswer: (answerData) => api.post('/answers/submit', answerData),
  completeExam: (attemptId) => api.post('/answers/complete-exam', { attempt_id: attemptId }),
  getAttemptResults: (attemptId) => api.get(`/answers/attempt/${attemptId}/results`),
};

// Dashboard API
export const dashboardAPI = {
  getAdminStats: () => api.get('/dashboard/admin/stats'),
  getExamStats: (examId) => api.get(`/dashboard/admin/exam/${examId}/stats`),
  getStudentDashboard: () => api.get('/dashboard/student/dashboard'),
};

export default api;