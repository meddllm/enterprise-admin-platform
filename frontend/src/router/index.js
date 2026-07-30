import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'
import { usePermissionStore } from '@/store/permission'
import { ElMessage } from 'element-plus'
import { refreshAccessToken, getUserInfo } from '@/api/account'
import { getRefreshToken, setRefreshToken, getDeviceId, removeRefreshToken } from '@/utils/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/layout/index.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页' },
      },
      {
        path: 'system/users',
        name: 'SystemUsers',
        component: () => import('@/views/system/user/index.vue'),
        meta: { title: '用户管理', permission: 'sys:user:list' },
      },
      {
        path: 'system/roles',
        name: 'SystemRoles',
        component: () => import('@/views/system/role/index.vue'),
        meta: { title: '角色管理', permission: 'sys:role:list' },
      },
      {
        path: 'system/menus',
        name: 'SystemMenus',
        component: () => import('@/views/system/menu/index.vue'),
        meta: { title: '菜单管理', permission: 'sys:menu:list' },
      },
      {
        path: 'org/groups',
        name: 'OrgGroups',
        component: () => import('@/views/org/group.vue'),
        meta: { title: '集团管理', permission: 'sys:group:list' },
      },
      {
        path: 'org/companies',
        name: 'OrgCompanies',
        component: () => import('@/views/org/company.vue'),
        meta: { title: '公司管理', permission: 'sys:company:list' },
      },
      {
        path: 'org/departments',
        name: 'OrgDepartments',
        component: () => import('@/views/org/department.vue'),
        meta: { title: '部门管理', permission: 'sys:dept:list' },
      },
      {
        path: 'dict/types',
        name: 'DictTypes',
        component: () => import('@/views/dict/type.vue'),
        meta: { title: '字典类型', permission: 'sys:dict:list' },
      },
      {
        path: 'dict/entries',
        name: 'DictEntries',
        component: () => import('@/views/dict/entry.vue'),
        meta: { title: '字典条目', permission: 'sys:dict:list' },
      },
      {
        path: 'config/list',
        name: 'ConfigList',
        component: () => import('@/views/config/index.vue'),
        meta: { title: '系统配置', permission: 'sys:config:edit' },
      },
      {
        path: 'usercenter',
        name: 'UserCenter',
        component: () => import('@/views/usercenter/index.vue'),
        meta: { title: '个人中心' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()

  if (to.path === '/login') {
    if (userStore.isLoggedIn) return next('/')
    return next()
  }

  if (!userStore.isLoggedIn) {
    const refresh = getRefreshToken()
    if (!refresh) return next('/login')

    try {
      const data = await refreshAccessToken({ refresh, device_id: getDeviceId() })
      userStore.setToken(data.access)
      if (data.refresh) setRefreshToken(data.refresh)
      const userInfo = await getUserInfo()
      userStore.updateUserInfo(userInfo)
    } catch (e) {
      userStore.logout()
      removeRefreshToken()
      return next('/login')
    }
  }

  const permissionStore = usePermissionStore()
  if (permissionStore.permissions.length === 0) {
    try {
      await permissionStore.loadPermissions()
    } catch (e) {
      console.warn('Failed to load permissions:', e)
    }
  }

  // 权限守卫：检查路由需要的权限
  const requiredPerm = to.meta?.permission
  if (requiredPerm && !permissionStore.hasPermission(requiredPerm)) {
    ElMessage.warning('暂无访问权限，已跳转至首页')
    return next('/dashboard')
  }

  next()
})

export default router
