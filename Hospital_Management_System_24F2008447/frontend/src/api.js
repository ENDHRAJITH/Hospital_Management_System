import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('hms_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
}, error => {
  console.error('Request error:', error)
  return Promise.reject(error)
})

api.interceptors.response.use(
  response => response,
  error => {
    // Handle 401 Unauthorized - token expired
    if (error.response?.status === 401) {
      localStorage.removeItem('hms_token')
      localStorage.removeItem('hms_user')
      localStorage.removeItem('hms_profile')
      // Redirect to login after a small delay to allow error message display
      setTimeout(() => {
        window.location.href = '/login'
      }, 1000)
    }
    
    // Log network errors
    if (!error.response) {
      console.error('Network error:', error.message)
    }
    
    return Promise.reject(error)
  }
)

export default api
