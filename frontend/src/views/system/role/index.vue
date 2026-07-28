<template>
  <div class="role-container">
    <!-- 顶部操作栏 -->
    <div class="role-header">
      <el-button type="primary" @click="handleCreate">
        <el-icon style="margin-right: 4px"><Plus /></el-icon>
        新增角色
      </el-button>
    </div>

    <!-- 表格 -->
    <el-table
      v-loading="loading"
      :data="tableData"
      border
      stripe
      style="width: 100%"
    >
      <template #empty>
        <el-empty description="暂无角色数据" />
      </template>

      <el-table-column prop="name" label="角色名称" min-width="120" />
      <el-table-column prop="code" label="角色编码" min-width="140" />
      <el-table-column prop="permission_count" label="权限数量" width="100" align="center" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status ? 'success' : 'danger'" size="small">
            {{ row.status ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" min-width="160" />
      <el-table-column label="操作" width="240" fixed="right" align="center">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">
            编辑
          </el-button>
          <el-button type="primary" link size="small" @click="handleAssignPermission(row)">
            分配权限
          </el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="role-pagination">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        background
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </div>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑角色' : '新增角色'"
      width="520px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入角色名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="角色编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入角色编码" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 分配权限抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      :title="'分配权限 - ' + currentRoleName"
      size="360px"
      :close-on-click-modal="false"
    >
      <el-tree
        v-loading="permissionLoading"
        :data="permissionTree"
        ref="treeRef"
        node-key="id"
        show-checkbox
        :default-checked-keys="checkedIds"
        :check-strictly="false"
        default-expand-all
        highlight-current
      />

      <template #footer>
        <el-button @click="drawerVisible = false">取消</el-button>
        <el-button type="primary" :loading="permissionSubmitLoading" @click="handleSavePermissions">
          保存
        </el-button>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getRoles,
  getRole,
  createRole,
  updateRole,
  deleteRole,
  assignPermissions,
  getAllPermissions
} from '@/api/rbac'

// ==================== 表格数据 ====================
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const pagination = reactive({
  page: 1,
  page_size: 10
})

// ==================== 对话框 ====================
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({
  name: '',
  code: '',
  status: true,
  remark: ''
})

const rules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入角色编码', trigger: 'blur' }]
}

// ==================== 权限抽屉 ====================
const drawerVisible = ref(false)
const currentRoleId = ref(null)
const currentRoleName = ref('')
const permissionLoading = ref(false)
const permissionSubmitLoading = ref(false)
const permissionTree = ref([])
const checkedIds = ref([])
const treeRef = ref(null)

// ==================== 数据请求 ====================
async function fetchRoles() {
  loading.value = true
  try {
    const data = await getRoles({
      page: pagination.page,
      page_size: pagination.page_size
    })
    tableData.value = data.list || data.results || []
    total.value = data.total || 0
  } catch (err) {
    ElMessage.error(err.message || '获取角色列表失败')
  } finally {
    loading.value = false
  }
}

// ==================== 分页 ====================
function handlePageChange() {
  fetchRoles()
}

function handleSizeChange() {
  pagination.page = 1
  fetchRoles()
}

// ==================== 新增 / 编辑 ====================
function handleCreate() {
  isEdit.value = false
  editId.value = null
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true
  editId.value = row.id
  form.name = row.name
  form.code = row.code
  form.status = row.status
  form.remark = row.remark || ''
  dialogVisible.value = true
}

function resetForm() {
  formRef.value?.resetFields()
  form.name = ''
  form.code = ''
  form.status = true
  form.remark = ''
  editId.value = null
  isEdit.value = false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const payload = {
      name: form.name,
      code: form.code,
      status: form.status,
      remark: form.remark
    }

    if (isEdit.value) {
      await updateRole(editId.value, payload)
      ElMessage.success('角色更新成功')
    } else {
      await createRole(payload)
      ElMessage.success('角色创建成功')
    }

    dialogVisible.value = false
    fetchRoles()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

// ==================== 删除 ====================
function handleDelete(row) {
  ElMessageBox.confirm(
    `确定要删除角色「${row.name}」吗？删除后不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  )
    .then(async () => {
      try {
        await deleteRole(row.id)
        ElMessage.success('角色删除成功')
        // 如果当前页删光了, 回退一页
        if (tableData.value.length === 1 && pagination.page > 1) {
          pagination.page--
        }
        fetchRoles()
      } catch (err) {
        ElMessage.error(err.message || '删除失败')
      }
    })
    .catch(() => {
      // 用户取消
    })
}

// ==================== 权限分配 ====================
async function handleAssignPermission(row) {
  currentRoleId.value = row.id
  currentRoleName.value = row.name
  drawerVisible.value = true
  permissionLoading.value = true

  try {
    const [allPermissions, roleDetail] = await Promise.all([
      getAllPermissions(),
      getRole(row.id)
    ])

    // 构建权限树
    permissionTree.value = buildPermissionTree(allPermissions)

    // 获取当前角色的权限 ID（detail 接口返回 permissions 数组）
    checkedIds.value = (roleDetail.permissions || []).map(p => p.id)
  } catch (err) {
    ElMessage.error(err.message || '获取权限数据失败')
  } finally {
    permissionLoading.value = false
  }
}

function buildPermissionTree(flatPermissions) {
  const moduleMap = {}

  flatPermissions.forEach(perm => {
    const module = perm.module || '未分类'
    if (!moduleMap[module]) {
      moduleMap[module] = {
        id: 'module-' + module,
        label: module,
        children: []
      }
    }
    moduleMap[module].children.push({
      id: perm.id,
      label: perm.name + ' (' + perm.code + ')'
    })
  })

  return Object.values(moduleMap)
}

async function handleSavePermissions() {
  const checkedKeys = treeRef.value.getCheckedKeys()
  const halfCheckedKeys = treeRef.value.getHalfCheckedKeys()
  const allChecked = [...checkedKeys, ...halfCheckedKeys]
  // 过滤掉模块节点, 只保留权限节点
  const permissionIds = allChecked.filter(key => typeof key === 'number' || !String(key).startsWith('module-'))

  permissionSubmitLoading.value = true
  try {
    await assignPermissions(currentRoleId.value, permissionIds)
    ElMessage.success('权限分配成功')
    drawerVisible.value = false
    fetchRoles()
  } catch (err) {
    ElMessage.error(err.message || '权限分配失败')
  } finally {
    permissionSubmitLoading.value = false
  }
}

// ==================== 初始化 ====================
onMounted(() => {
  fetchRoles()
})
</script>

<style scoped>
.role-container {
  padding: 20px;
}

.role-header {
  margin-bottom: 16px;
}

.role-pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
