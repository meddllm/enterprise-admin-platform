import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '@/api/request'

export const usePermissionStore = defineStore('permission', () => {
  const permissions = ref([])
  const menus = ref([])

  function hasPermission(code) {
    if (!code) return true
    if (Array.isArray(code)) {
      return code.some(c => permissions.value.includes(c))
    }
    return permissions.value.includes(code)
  }

  async function loadPermissions() {
    const data = await request({ url: '/rbac/my-permissions/' })
    permissions.value = data.permissions || []
    menus.value = data.menus || []
  }

  return { permissions, menus, hasPermission, loadPermissions }
})
