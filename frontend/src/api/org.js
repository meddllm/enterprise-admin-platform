import request from './request'

// ── 集团 ──
export function getGroups(params) { return request({ url: '/org/groups/', params }) }
export function getGroup(id) { return request({ url: `/org/groups/${id}/` }) }
export function createGroup(data) { return request({ url: '/org/groups/', method: 'post', data }) }
export function updateGroup(id, data) { return request({ url: `/org/groups/${id}/`, method: 'put', data }) }
export function deleteGroup(id) { return request({ url: `/org/groups/${id}/`, method: 'delete' }) }

// ── 公司 ──
export function getCompanies(params) { return request({ url: '/org/companies/', params }) }
export function getCompany(id) { return request({ url: `/org/companies/${id}/` }) }
export function createCompany(data) { return request({ url: '/org/companies/', method: 'post', data }) }
export function updateCompany(id, data) { return request({ url: `/org/companies/${id}/`, method: 'put', data }) }
export function deleteCompany(id) { return request({ url: `/org/companies/${id}/`, method: 'delete' }) }

// ── 部门 ──
export function getDepartments(params) { return request({ url: '/org/departments/', params }) }
export function getDepartmentTree(companyId) { return request({ url: '/org/departments/tree/', params: companyId ? { company_id: companyId } : {} }) }
export function createDepartment(data) { return request({ url: '/org/departments/', method: 'post', data }) }
export function updateDepartment(id, data) { return request({ url: `/org/departments/${id}/`, method: 'put', data }) }
export function deleteDepartment(id) { return request({ url: `/org/departments/${id}/`, method: 'delete' }) }

// ── 用户部门关联 ──
export function getUserDepartments(params) { return request({ url: '/org/user-departments/', params }) }
export function assignUserDepartment(data) { return request({ url: '/org/user-departments/', method: 'post', data }) }
export function removeUserDepartment(id) { return request({ url: `/org/user-departments/${id}/`, method: 'delete' }) }
export function getMyDepartments() { return request({ url: '/org/user-departments/my-departments/' }) }
export function setPrimaryDepartment(data) { return request({ url: '/org/user-departments/set-primary/', method: 'post', data }) }

// ── 部门管理员 ──
export function getDeptAdmins(params) { return request({ url: '/org/dept-admins/', params }) }
export function assignDeptAdmin(data) { return request({ url: '/org/dept-admins/', method: 'post', data }) }
export function removeDeptAdmin(id) { return request({ url: `/org/dept-admins/${id}/`, method: 'delete' }) }
export function getMyManagedDepts() { return request({ url: '/org/dept-admins/my-managed/' }) }
export function getManagedUsers(deptId) { return request({ url: '/org/dept-admins/managed-users/', params: { department_id: deptId } }) }
