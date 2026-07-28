import { usePermissionStore } from '@/store/permission'

export default {
  mounted(el, binding) {
    const { hasPermission } = usePermissionStore()
    const required = binding.value
    if (required && !hasPermission(required)) {
      el.parentNode?.removeChild(el)
    }
  },
}
