import request from './request'

export function getUsers(params) { return request({ url: '/users/', params }) }
export function getUser(id) { return request({ url: `/users/${id}/` }) }
export function createUser(data) { return request({ url: '/users/', method: 'post', data }) }
export function updateUser(id, data) { return request({ url: `/users/${id}/`, method: 'put', data }) }
export function deleteUser(id) { return request({ url: `/users/${id}/`, method: 'delete' }) }
export function assignRoles(id, roleIds) { return request({ url: `/users/${id}/assign-roles/`, method: 'post', data: { role_ids: roleIds } }) }
