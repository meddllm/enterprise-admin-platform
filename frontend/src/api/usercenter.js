import request from './request'

export function getProfile() { return request({ url: '/usercenter/profile/' }) }
export function updateProfile(data) { return request({ url: '/usercenter/profile/', method: 'put', data }) }
export function uploadAvatar(file) {
  const formData = new FormData()
  formData.append('avatar', file)
  return request({ url: '/usercenter/profile/', method: 'post', data: formData })
}
export function changePassword(data) { return request({ url: '/usercenter/password/', method: 'put', data }) }
export function sendCode(data) { return request({ url: '/usercenter/send-code/', method: 'post', data }) }
export function bindPhone(data) { return request({ url: '/usercenter/bind-phone/', method: 'put', data }) }
export function bindEmail(data) { return request({ url: '/usercenter/bind-email/', method: 'put', data }) }
export function getSecurityOverview() { return request({ url: '/usercenter/security-overview/' }) }
export function getDevices() { return request({ url: '/usercenter/devices/' }) }
export function kickDevice(deviceId) { return request({ url: `/usercenter/devices/${deviceId}/`, method: 'delete' }) }
export function getLoginHistory(params) { return request({ url: '/usercenter/login-history/', params }) }
