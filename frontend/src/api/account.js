import request from './request'

export function login(data) {
  return request({ url: '/auth/login/', method: 'post', data })
}

export function refreshToken(data) {
  return request({ url: '/auth/refresh/', method: 'post', data })
}

export function refreshAccessToken(data) {
  return request({ url: '/auth/refresh/', method: 'post', data, skipAuthRefresh: true })
}

export function logout() {
  return request({ url: '/auth/logout/', method: 'post' })
}

export function getCaptcha() {
  return request({ url: '/auth/captcha/', method: 'get' })
}

export function getUserInfo() {
  return request({ url: '/auth/userinfo/', method: 'get' })
}
