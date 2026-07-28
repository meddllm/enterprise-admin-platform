const TOKEN_KEY = 'refresh_token'
const DEVICE_KEY = 'device_id'

export function getRefreshToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setRefreshToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeRefreshToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getDeviceId() {
  let id = localStorage.getItem(DEVICE_KEY)
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem(DEVICE_KEY, id)
  }
  return id
}
