<template>
  <el-tree
    ref="treeRef"
    :data="treeData"
    :props="treeProps"
    node-key="id"
    :highlight-current="highlightCurrent"
    :expand-on-click-node="true"
    :lazy="lazy"
    :load="lazy ? loadNode : null"
    :default-expand-all="!lazy"
    v-bind="$attrs"
    @node-click="handleNodeClick"
  >
    <template #default="{ node, data }">
      <slot name="node" :node="node" :data="data">
        <span class="org-tree-node">
          <span>{{ data.name }}</span>
          <span v-if="showCount && data.user_count !== undefined" class="org-tree-count">
            ({{ data.user_count }})
          </span>
        </span>
      </slot>
    </template>
  </el-tree>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  treeData: { type: Array, default: () => [] },
  showCount: { type: Boolean, default: false },
  highlightCurrent: { type: Boolean, default: true },
  lazy: { type: Boolean, default: false },
  loadNode: { type: Function, default: null },
})

const emit = defineEmits(['node-click'])

const treeRef = ref(null)
const treeProps = { label: 'name', children: 'children' }

function handleNodeClick(data, node) {
  emit('node-click', data, node)
}

function getTreeRef() {
  return treeRef.value
}

defineExpose({ getTreeRef })
</script>

<style scoped>
.org-tree-node {
  display: flex;
  justify-content: space-between;
  width: 100%;
}
.org-tree-count {
  color: #909399;
  font-size: 12px;
}
</style>
