import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '@/api/request'

export const useAppStore = defineStore('app', () => {
  const config = ref({})
  const dictCache = ref({})

  async function loadConfig() {
    const data = await request({ url: '/public/config/' })
    config.value = data
  }

  async function loadDict(typeCode) {
    if (dictCache.value[typeCode]) return dictCache.value[typeCode]
    const data = await request({ url: `/dict/entries/?type=${typeCode}` })
    dictCache.value[typeCode] = data
    return data
  }

  return { config, dictCache, loadConfig, loadDict }
})
