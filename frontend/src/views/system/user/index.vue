<template>
  <div class="user-management">
    <!-- 搜索栏 -->
    <el-card class="search-card" shadow="never">
      <el-form :model="queryParams" inline>
        <el-form-item label="用户名/昵称">
          <el-input
            v-model="queryParams.search"
            placeholder="请输入用户名或昵称"
            clearable
            @keyup.enter="handleSearch"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="启用" value="true" />
            <el-option label="禁用" value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 表格 -->
    <el-card class="table-card" shadow="never">
      <div class="table-header">
        <span class="table-title">用户列表</span>
        <el-button type="primary" @click="handleCreate">新增用户</el-button>
      </div>

      <el-table v-loading="loading" :data="users" stripe border style="width: 100%">
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="nickname" label="昵称" min-width="120" />
        <el-table-column prop="phone" label="手机号" min-width="130" />
        <el-table-column prop="employee_no" label="工号" min-width="100" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="resolveStatusType(row.status)">
              {{ resolveStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="date_joined" label="创建时间" min-width="160" />
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="primary" @click="handleAssignRole(row)">分配角色</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="暂无用户数据" />
        </template>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="fetchUsers"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>

    <!-- 新增 / 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '新增用户' : '编辑用户'"
      width="550px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            :placeholder="dialogMode === 'create' ? '请输入密码' : '留空则不修改密码'"
            show-password
          />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="form.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="工号" prop="employee_no">
          <el-input v-model="form.employee_no" placeholder="请输入工号" />
        </el-form-item>
        <el-form-item label="职位" prop="position">
          <el-input v-model="form.position" placeholder="请输入职位" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-select v-model="form.gender" placeholder="请选择性别" style="width: 100%">
            <el-option label="未知" value="0" />
            <el-option label="男" value="1" />
            <el-option label="女" value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-switch v-model="form.status" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 分配角色对话框 -->
    <el-dialog
      v-model="roleDialogVisible"
      :title="`分配角色 - ${currentUser?.username || ''}`"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-transfer
        v-model="selectedRoles"
        :data="allRoles"
        :titles="['未分配角色', '已分配角色']"
        filterable
        filter-placeholder="搜索角色"
        style="display: flex; justify-content: center"
      />
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="roleSubmitLoading" @click="handleRoleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUsers, createUser, updateUser, deleteUser, getUser, assignRoles } from '@/api/users'
import { getRoles } from '@/api/rbac'

// ==================== 搜索 & 列表 ====================

const loading = ref(false)
const users = ref([])
const total = ref(0)

const queryParams = reactive({
  search: '',
  status: '',
  page: 1,
  page_size: 10,
})

function buildQueryParams() {
  const params = {}
  if (queryParams.search) params.search = queryParams.search
  if (queryParams.status !== '' && queryParams.status != null) params.status = queryParams.status
  params.page = queryParams.page
  params.page_size = queryParams.page_size
  return params
}

async function fetchUsers() {
  loading.value = true
  try {
    const data = await getUsers(buildQueryParams())
    users.value = data?.results ?? data?.items ?? []
    total.value = data?.count ?? data?.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '获取用户列表失败')
    users.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  queryParams.page = 1
  fetchUsers()
}

function handleReset() {
  queryParams.search = ''
  queryParams.status = ''
  queryParams.page = 1
  fetchUsers()
}

function handleSizeChange() {
  queryParams.page = 1
  fetchUsers()
}

// ==================== 状态展示辅助 ====================

function isStatusActive(val) {
  return val === true || val === 'true' || val === 1 || val === '1'
}

function resolveStatusType(val) {
  return isStatusActive(val) ? 'success' : 'danger'
}

function resolveStatusText(val) {
  return isStatusActive(val) ? '启用' : '禁用'
}

// ==================== 新增 / 编辑 ====================

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)

function defaultForm() {
  return {
    username: '',
    password: '',
    nickname: '',
    phone: '',
    email: '',
    employee_no: '',
    position: '',
    gender: '0',
    status: true,
  }
}

const form = reactive(defaultForm())

const formRules = computed(() => ({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password:
    dialogMode.value === 'create'
      ? [{ required: true, message: '请输入密码', trigger: 'blur' }]
      : [],
}))

function handleCreate() {
  dialogMode.value = 'create'
  editingId.value = null
  Object.assign(form, defaultForm())
  dialogVisible.value = true
  nextTick(() => formRef.value?.clearValidate())
}

function handleEdit(row) {
  dialogMode.value = 'edit'
  editingId.value = row.id
  form.username = row.username || ''
  form.password = ''
  form.nickname = row.nickname || ''
  form.phone = row.phone || ''
  form.email = row.email || ''
  form.employee_no = row.employee_no || ''
  form.position = row.position || ''
  form.gender = String(row.gender ?? '0')
  form.status = isStatusActive(row.status)
  dialogVisible.value = true
  nextTick(() => formRef.value?.clearValidate())
}

function handleDialogClosed() {
  Object.assign(form, defaultForm())
  editingId.value = null
  formRef.value?.clearValidate()
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const payload = { ...form }
    // Normalize status — always send boolean
    payload.status = payload.status === true || payload.status === 'true'

    // Edit mode: drop empty password so backend leaves it unchanged
    if (dialogMode.value === 'edit' && !payload.password) {
      delete payload.password
    }

    if (dialogMode.value === 'create') {
      await createUser(payload)
      ElMessage.success('用户创建成功')
    } else {
      await updateUser(editingId.value, payload)
      ElMessage.success('用户更新成功')
    }

    dialogVisible.value = false
    fetchUsers()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

// ==================== 删除 ====================

function handleDelete(row) {
  ElMessageBox.confirm(
    `确定要删除用户「${row.username}」吗？此操作不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
    .then(async () => {
      try {
        await deleteUser(row.id)
        ElMessage.success('删除成功')
        // 如果当前页只剩一条记录且不是第一页，回退一页
        if (users.value.length === 1 && queryParams.page > 1) {
          queryParams.page--
        }
        fetchUsers()
      } catch (e) {
        ElMessage.error(e.message || '删除失败')
      }
    })
    .catch(() => {
      // 用户取消操作
    })
}

// ==================== 分配角色 ====================

const roleDialogVisible = ref(false)
const currentUser = ref(null)
const allRoles = ref([])
const selectedRoles = ref([])
const roleSubmitLoading = ref(false)

async function handleAssignRole(row) {
  currentUser.value = row
  selectedRoles.value = []
  roleDialogVisible.value = true

  try {
    // 加载全部角色
    const rolesData = await getRoles({ page_size: 999 })
    const roles = rolesData?.results ?? rolesData?.items ?? rolesData ?? []
    allRoles.value = roles.map((r) => ({
      key: r.id,
      label: r.name,
    }))

    // 加载用户当前角色
    if (row.roles && Array.isArray(row.roles)) {
      // 用户对象中已包含角色信息
      selectedRoles.value = row.roles.map((r) => (typeof r === 'object' ? r.id : r))
    } else {
      // 请求用户详情获取角色
      try {
        const userData = await getUser(row.id)
        if (userData.roles && Array.isArray(userData.roles)) {
          selectedRoles.value = userData.roles.map((r) => (typeof r === 'object' ? r.id : r))
        }
      } catch (e) {
        ElMessage.warning('无法获取用户当前角色')
      }
    }
  } catch (e) {
    ElMessage.error(e.message || '加载角色列表失败')
  }
}

async function handleRoleSubmit() {
  if (!currentUser.value) return
  roleSubmitLoading.value = true
  try {
    await assignRoles(currentUser.value.id, selectedRoles.value)
    ElMessage.success('角色分配成功')
    roleDialogVisible.value = false
    fetchUsers()
  } catch (e) {
    ElMessage.error(e.message || '角色分配失败')
  } finally {
    roleSubmitLoading.value = false
  }
}

// ==================== 生命周期 ====================

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.user-management {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.search-card :deep(.el-card__body) {
  padding-bottom: 0;
}

.table-card .table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.table-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
