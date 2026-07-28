<template>
  <div class="menu-container">
    <div class="menu-header">
      <el-button type="primary" @click="handleAdd(null)">新增菜单</el-button>
    </div>

    <el-table
      v-loading="tableLoading"
      :data="menuTree"
      row-key="id"
      :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
      default-expand-all
      border
      stripe
      class="menu-table"
    >
      <el-table-column prop="name" label="菜单名称" min-width="180" />
      <el-table-column prop="icon" label="图标" width="100" align="center" />
      <el-table-column prop="path" label="路由路径" min-width="160" />
      <el-table-column prop="type" label="类型" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="typeTagMap[row.type]" size="small">
            {{ typeLabelMap[row.type] || row.type }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="permission_code" label="权限编码" min-width="160" />
      <el-table-column prop="sort" label="排序" width="80" align="center" />
      <el-table-column prop="visible" label="可见" width="80" align="center">
        <template #default="{ row }">
          {{ row.visible ? '是' : '否' }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="240" align="center" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleAdd(row)">新增子菜单</el-button>
          <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Create / Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="上级菜单" prop="parent">
          <el-tree-select
            v-model="form.parent"
            :data="menuTreeOptions"
            :props="{ label: 'label', children: 'children' }"
            check-strictly
            node-key="id"
            placeholder="无（一级菜单）"
            clearable
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="菜单名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入菜单名称" />
        </el-form-item>

        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择类型" style="width: 100%">
            <el-option label="目录" value="directory" />
            <el-option label="菜单" value="menu" />
            <el-option label="按钮" value="button" />
          </el-select>
        </el-form-item>

        <el-form-item label="路由路径">
          <el-input v-model="form.path" placeholder="请输入路由路径" />
        </el-form-item>

        <el-form-item label="组件路径">
          <el-input v-model="form.component" placeholder="请输入组件路径" />
        </el-form-item>

        <el-form-item label="图标">
          <el-input v-model="form.icon" placeholder="请输入图标名称" />
        </el-form-item>

        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" :max="9999" />
        </el-form-item>

        <el-form-item label="权限编码">
          <el-input v-model="form.permission_code" placeholder="请输入权限编码" />
        </el-form-item>

        <el-form-item label="可见">
          <el-switch v-model="form.visible" />
        </el-form-item>

        <el-form-item label="缓存">
          <el-switch v-model="form.keep_alive" />
        </el-form-item>

        <el-form-item label="启用">
          <el-switch v-model="form.status" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMenus, createMenu, updateMenu, deleteMenu } from '@/api/rbac'

// ── Type mapping ────────────────────────────────────────────────────
const typeTagMap = {
  directory: 'info',
  menu: 'success',
  button: 'warning',
}
const typeLabelMap = {
  directory: '目录',
  menu: '菜单',
  button: '按钮',
}

// ── Table state ─────────────────────────────────────────────────────
const tableLoading = ref(false)
const menuTree = ref([])

// ── Dialog state ────────────────────────────────────────────────────
const dialogVisible = ref(false)
const dialogTitle = ref('新增菜单')
const submitLoading = ref(false)
const editingId = ref(null)
const formRef = ref(null)

const defaultForm = () => ({
  parent: null,
  name: '',
  type: '',
  path: '',
  component: '',
  icon: '',
  sort: 0,
  permission_code: '',
  visible: true,
  keep_alive: false,
  status: true,
})

const form = ref(defaultForm())

const rules = {
  name: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

// ── Menu tree options for el-tree-select ────────────────────────────
const menuTreeOptions = ref([])

function buildTreeOptions(tree) {
  if (!tree || !Array.isArray(tree)) return []
  return tree.map((menu) => ({
    id: menu.id,
    label: menu.name,
    children: menu.children && menu.children.length > 0
      ? buildTreeOptions(menu.children)
      : undefined,
  }))
}

function addIndentPrefix(nodes, level) {
  if (!nodes || !Array.isArray(nodes)) return
  for (const node of nodes) {
    if (level > 0) {
      const prefix = '├─ '.repeat(level)
      node.label = prefix + node.label
    }
    if (node.children && node.children.length > 0) {
      addIndentPrefix(node.children, level + 1)
    }
  }
}

// ── Data loading ────────────────────────────────────────────────────
async function loadMenus() {
  tableLoading.value = true
  try {
    const data = await getMenus()
    menuTree.value = data || []
    rebuildTreeOptions()
  } catch (e) {
    ElMessage.error('加载菜单失败')
  } finally {
    tableLoading.value = false
  }
}

function rebuildTreeOptions() {
  const options = buildTreeOptions(menuTree.value)
  addIndentPrefix(options, 0)
  menuTreeOptions.value = options
}

// ── Add ─────────────────────────────────────────────────────────────
function handleAdd(parentRow) {
  editingId.value = null
  form.value = defaultForm()
  if (parentRow) {
    form.value.parent = parentRow.id
  }
  dialogTitle.value = '新增菜单'
  dialogVisible.value = true
}

// ── Edit ────────────────────────────────────────────────────────────
function handleEdit(row) {
  editingId.value = row.id
  form.value = {
    parent: row.parent ?? null,
    name: row.name ?? '',
    type: row.type ?? '',
    path: row.path ?? '',
    component: row.component ?? '',
    icon: row.icon ?? '',
    sort: row.sort ?? 0,
    permission_code: row.permission_code ?? '',
    visible: row.visible ?? true,
    keep_alive: row.keep_alive ?? false,
    status: row.status ?? true,
  }
  dialogTitle.value = '编辑菜单'
  dialogVisible.value = true
}

// ── Delete ──────────────────────────────────────────────────────────
function handleDelete(row) {
  if (row.children && row.children.length > 0) {
    ElMessage.warning('请先删除子菜单')
    return
  }
  ElMessageBox.confirm('确定要删除该菜单吗？删除后不可恢复。', '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      await deleteMenu(row.id)
      ElMessage.success('删除成功')
      await loadMenus()
    } catch (e) {
      ElMessage.error(e.message || '删除失败')
    }
  }).catch(() => {
    /* user cancelled */
  })
}

// ── Submit ──────────────────────────────────────────────────────────
async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  const payload = { ...form.value }

  // Convert parent=null (no parent) to a sensible API value.
  // Some backends expect null for top-level, keep as-is.
  if (payload.parent === null || payload.parent === undefined) {
    payload.parent = null
  }

  try {
    if (editingId.value) {
      await updateMenu(editingId.value, payload)
      ElMessage.success('更新成功')
    } else {
      await createMenu(payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    await loadMenus()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

// ── Dialog closed ───────────────────────────────────────────────────
function handleDialogClosed() {
  editingId.value = null
  form.value = defaultForm()
  formRef.value?.resetFields()
}

// ── Init ────────────────────────────────────────────────────────────
onMounted(() => {
  loadMenus()
})
</script>

<style scoped>
.menu-container {
  padding: 0;
}

.menu-header {
  margin-bottom: 16px;
}

.menu-table {
  width: 100%;
}
</style>
