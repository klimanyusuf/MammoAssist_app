import axios from 'axios'

const API_URL = 'http://localhost:8000/api'

// Create axios instance with auth header
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Handle token refresh on 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        const refresh = localStorage.getItem('refresh_token')
        const response = await axios.post(`${API_URL}/auth/refresh/`, { refresh })
        localStorage.setItem('access_token', response.data.access)
        originalRequest.headers.Authorization = `Bearer ${response.data.access}`
        return api(originalRequest)
      } catch (e) {
        localStorage.clear()
        window.location.href = '/login'
        return Promise.reject(e)
      }
    }
    return Promise.reject(error)
  }
)

// Auth endpoints
export const auth = {
  login: (username, password) => api.post('/auth/login/', { username, password }),
  register: (data) => api.post('/auth/register/', data),
  logout: () => {
    localStorage.clear()
    window.location.href = '/login'
  },
}

// Screening endpoints
export const screenings = {
  analyze: (file) => {
    const formData = new FormData()
    formData.append('image', file)
    return api.post('/analyze/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  getHistory: () => api.get('/screenings/'),
  getDetail: (id) => api.get(`/screenings/${id}/`),
}

// LLM Chat endpoints
export const chat = {
  sendMessage: (message, context = {}, sessionId = null) =>
    api.post('/chat/', { message, context, session_id: sessionId }),
  getHistory: () => api.get('/chat/'),
}

export default api