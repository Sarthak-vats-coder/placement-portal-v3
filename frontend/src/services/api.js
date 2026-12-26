import axios from 'axios'
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://127.0.0.1:5000' : '/api'), timeout: 15000 })
export const currentRole = () => sessionStorage.getItem('role')
export const currentToken = () => sessionStorage.getItem('token')
export const demoSession = () => sessionStorage.getItem('demo_session')
export function clearAuth() {
  for (const key of ['token', 'role', 'demo_session']) sessionStorage.removeItem(key)
  for (const key of ['token', 'role']) localStorage.removeItem(key)
}
export function saveAuth(data) {
  sessionStorage.setItem('token', data.access_token)
  sessionStorage.setItem('role', data.role)
  if (data.demo_session) sessionStorage.setItem('demo_session', data.demo_session)
  else sessionStorage.removeItem('demo_session')
}
export async function enterDemo(role) {
  const {data} = await api.post('/demo/login', {role, session: demoSession() || undefined})
  saveAuth(data); return data
}
export async function resetDemo(role) {
  const {data} = await api.post('/demo/reset', {role, session: demoSession()})
  saveAuth(data); return data
}
api.interceptors.request.use(config => {
  const token = currentToken()
  if (token && !config.url?.startsWith('/demo/') && config.url !== '/auth/login') config.headers.Authorization = `Bearer ${token}`
  return config
})
api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401 && currentToken() && !error.config?.url?.startsWith('/demo/') && error.config?.url !== '/auth/login') {
    clearAuth(); window.location.assign(import.meta.env.BASE_URL)
  }
  return Promise.reject(error)
})
export default api
