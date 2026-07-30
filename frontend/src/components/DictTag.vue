<template>
  <el-tag
    :type="tagType"
    :size="size"
    v-bind="$attrs"
  >
    {{ label }}
  </el-tag>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getDictEntriesByType } from '@/api/dict'

const props = defineProps({
  dictType: { type: String, required: true },
  value: { type: [String, Number], default: '' },
  size: { type: String, default: 'default' },
})

const entryMap = ref({})

const label = computed(() => {
  const entry = entryMap.value[String(props.value)]
  return entry ? entry.label : props.value
})

const tagType = computed(() => {
  const entry = entryMap.value[String(props.value)]
  if (!entry) return 'info'
  const css = entry.css_class || ''
  const typeMap = { success: 'success', warning: 'warning', danger: 'danger', info: 'info', primary: '' }
  return typeMap[css] || 'info'
})

onMounted(async () => {
  try {
    const entries = await getDictEntriesByType(props.dictType) || []
    entryMap.value = {}
    entries.forEach(e => { entryMap.value[e.code] = e })
  } catch (e) { /* ignore */ }
})
</script>
