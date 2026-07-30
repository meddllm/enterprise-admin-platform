<template>
  <el-select
    v-model="currentValue"
    :placeholder="placeholder"
    :clearable="clearable"
    :disabled="disabled"
    v-bind="$attrs"
    @change="handleChange"
  >
    <el-option
      v-for="item in options"
      :key="item.code"
      :label="item.label"
      :value="item.code"
    />
  </el-select>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { getDictEntriesByType } from '@/api/dict'

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  dictType: { type: String, required: true },
  placeholder: { type: String, default: '请选择' },
  clearable: { type: Boolean, default: true },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'change'])

const currentValue = ref(props.modelValue)
const options = ref([])

watch(() => props.modelValue, v => { currentValue.value = v })

function handleChange(val) {
  emit('update:modelValue', val)
  emit('change', val)
}

onMounted(async () => {
  try {
    options.value = await getDictEntriesByType(props.dictType) || []
  } catch (e) {
    options.value = []
  }
})
</script>
