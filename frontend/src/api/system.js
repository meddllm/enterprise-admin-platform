import request from './request'

// ── 系统配置 ──
export function getConfigs(params) { return request({ url: '/system/configs/', params }) }
export function getConfig(id) { return request({ url: `/system/configs/${id}/` }) }
export function createConfig(data) { return request({ url: '/system/configs/', method: 'post', data }) }
export function updateConfig(id, data) { return request({ url: `/system/configs/${id}/`, method: 'put', data }) }
export function deleteConfig(id) { return request({ url: `/system/configs/${id}/`, method: 'delete' }) }

// 公开配置（登录页使用）
export function getPublicConfig() { return request({ url: '/public/config/' }) }
