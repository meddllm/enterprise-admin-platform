import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getRefreshToken, setRefreshToken, removeRefreshToken, getDeviceId } from '@/utils/auth'
import { ERROR_CODE } from '@/utils/constants'

const service = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// 请求拦截器 — 自动携带 token
service.interceptors.request.use(
  config => {
    const userStore = useUserStore()
    if (userStore.accessToken) {
      config.headers['Authorization'] = `Bearer ${userStore.accessToken}`
    }
    return config
  },
  error => Promise.reject(error)
)

// 响应拦截器
let isRefreshing = false
let refreshSubscribers = []

function onRefreshed(token) {
  refreshSubscribers.forEach(cb => cb(token))
  refreshSubscribers = []
}

function addRefreshSubscriber(cb) {
  refreshSubscribers.push(cb)
}

service.interceptors.response.use(
  response => {
    const { code, data, message } = response.data
    if (code === ERROR_CODE.SUCCESS) {
      return data
    }
    if (code === ERROR_CODE.TOKEN_EXPIRED) {
      return handleTokenRefresh(response.config)
    }
    if (code === ERROR_CODE.TOKEN_KICKED) {
      const userStore = useUserStore()
      userStore.logout()
      ElMessage.error('您的账号在其他设备登录，已被强制下线')
      window.location.href = '/login'
      return Promise.reject(new Error('kicked'))
    }
    const err = new Error(message || '请求失败')
    err.code = code
    return Promise.reject(err)
  },
  async error => {
    if (error.response?.status === 401) {
      return handleTokenRefresh(error.config)
    }
    ElMessage.error('网络错误，请稍后重试')
    return Promise.reject(error)
  }
)

async function handleTokenRefresh(config) {
  if (config?.skipAuthRefresh) {
    return Promise.reject(new Error('refresh failed'))
  }

  const retryRequest = token => {
    config.headers = config.headers || {}
    config.headers['Authorization'] = `Bearer ${token}`
    return service(config)
  }

  if (!isRefreshing) {
    isRefreshing = true
    try {
      const refresh = getRefreshToken()
      if (!refresh) throw new Error('missing refresh token')
      const { data } = await axios.post('/api/auth/refresh/', {
        refresh,
        device_id: getDeviceId(),
      })
      const userStore = useUserStore()
      userStore.accessToken = data.access
      if (data.refresh) setRefreshToken(data.refresh)
      onRefreshed(data.access)
      isRefreshing = false
      return retryRequest(data.access)
    } catch (e) {
      isRefreshing = false
      refreshSubscribers = []
      const userStore = useUserStore()
      userStore.logout()
      removeRefreshToken()
      window.location.href = '/login'
      return Promise.reject(e)
    }
  }

  return new Promise(resolve => {
    addRefreshSubscriber(token => {
      resolve(retryRequest(token))
    })
  })
}

// Lazy import to avoid circular dependency
import { useUserStore } from '@/store/user'

export default service
