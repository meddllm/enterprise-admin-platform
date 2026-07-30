import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const accessToken = ref('')
  const userInfo = ref(null)
  const avatarVersion = ref(0)
  const currentDeptId = ref(null)
  const myDepartments = ref([])

  const isLoggedIn = computed(() => !!accessToken.value)

  function setToken(token) {
    accessToken.value = token
  }

  function updateUserInfo(info) {
    userInfo.value = { ...(userInfo.value || {}), ...(info || {}) }
  }

  function bumpAvatarVersion() {
    avatarVersion.value = Date.now()
  }

  function logout() {
    accessToken.value = ''
    userInfo.value = null
    avatarVersion.value = 0
    currentDeptId.value = null
    myDepartments.value = []
  }

  return {
    accessToken,
    userInfo,
    avatarVersion,
    currentDeptId,
    myDepartments,
    isLoggedIn,
    setToken,
    updateUserInfo,
    bumpAvatarVersion,
    logout,
  }
})
