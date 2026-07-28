import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const accessToken = ref('')
  const userInfo = ref(null)
  const currentDeptId = ref(null)
  const myDepartments = ref([])

  const isLoggedIn = computed(() => !!accessToken.value)

  function setToken(token) {
    accessToken.value = token
  }

  function logout() {
    accessToken.value = ''
    userInfo.value = null
    currentDeptId.value = null
    myDepartments.value = []
  }

  return {
    accessToken,
    userInfo,
    currentDeptId,
    myDepartments,
    isLoggedIn,
    setToken,
    logout,
  }
})
