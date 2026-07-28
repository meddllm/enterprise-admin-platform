import request from './request'

export function getMyPermissions() { return request({ url: '/rbac/my-permissions/' }) }
export function getRoles(params) { return request({ url: '/rbac/roles/', params }) }
export function getRole(id) { return request({ url: `/rbac/roles/${id}/` }) }
export function createRole(data) { return request({ url: '/rbac/roles/', method: 'post', data }) }
export function updateRole(id, data) { return request({ url: `/rbac/roles/${id}/`, method: 'put', data }) }
export function deleteRole(id) { return request({ url: `/rbac/roles/${id}/`, method: 'delete' }) }
export function assignPermissions(id, permissionIds) { return request({ url: `/rbac/roles/${id}/assign-permissions/`, method: 'post', data: { permission_ids: permissionIds } }) }
export function getAllPermissions() { return request({ url: '/rbac/permissions/' }) }
export function getMenus() { return request({ url: '/rbac/menus/' }) }
export function getMenuTree() { return request({ url: '/rbac/menus/tree/' }) }
export function createMenu(data) { return request({ url: '/rbac/menus/', method: 'post', data }) }
export function updateMenu(id, data) { return request({ url: `/rbac/menus/${id}/`, method: 'put', data }) }
export function deleteMenu(id) { return request({ url: `/rbac/menus/${id}/`, method: 'delete' }) }
