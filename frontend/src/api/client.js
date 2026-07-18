import axios from 'axios'

const api = axios.create({ baseURL: '/api/v1' })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(null, async (error) => {
  if (error.response?.status === 401 && localStorage.getItem('refresh')) {
    try {
      const { data } = await axios.post('/api/v1/auth/refresh', {
        refresh: localStorage.getItem('refresh')
      })
      localStorage.setItem('access', data.access)
      error.config.headers.Authorization = `Bearer ${data.access}`
      return axios(error.config)
    } catch {
      localStorage.clear()
      window.location.href = '/login'
    }
  }
  return Promise.reject(error)
})

export default api
