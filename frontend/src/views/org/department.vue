<template>
  <div class="dept-container">
    <el-row :gutter="16" style="height: 100%">
      <!-- 左侧部门树 -->
      <el-col :span="6" style="height: 100%">
        <div class="dept-tree-panel">
          <div class="tree-header">
            <el-select v-model="selectedCompany" placeholder="选择公司" clearable style="width: 100%" @change="loadDeptTree">
              <el-option v-for="c in companyOptions" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </div>
          <div class="tree-body">
            <el-tree
              v-loading="treeLoading"
              :data="treeData"
              ref="treeRef"
              node-key="id"
              highlight-current
              :expand-on-click-node="true"
              :props="{ label: 'name', children: 'children' }"
              @node-click="handleNodeClick"
            >
              <template #default="{ data }">
                <span class="tree-node">
                  <span>{{ data.name }}</span>
                  <span class="tree-node-count" v-if="data.user_count !== undefined">
                    ({{ data.user_count }})
                  </span>
                </span>
              </template>
            </el-tree>
          </div>
          <div class="tree-actions">
            <el-button size="small" @click="handleAddDept(null)" :disabled="!selectedCompany">
              <el-icon><Plus /></el-icon> 新增
            </el-button>
            <el-button size="small" @click="handleAddChildDept" :disabled="!currentNode">
              <el-icon><Plus /></el-icon> 添加子部门
            </el-button>
          </div>
        </div>
      </el-col>

      <!-- 右侧用户列表 -->
      <el-col :span="18" style="height: 100%">
        <div class="dept-detail-panel">
          <template v-if="currentNode">
            <div class="detail-header">
              <span class="detail-title">{{ currentNode.name }} — 部门用户</span>
              <div>
                <el-button type="primary" size="small" @click="showAddUserDialog">
                  <el-icon><Plus /></el-icon> 添加用户
                </el-button>
                <el-button size="small" @click="showDeptAdmins">部门管理员</el-button>
                <el-button size="small" @click="handleEditDept">编辑部门</el-button>
                <el-button type="danger" size="small" @click="handleDeleteDept">删除部门</el-button>
              </div>
            </div>

            <el-table v-loading="userLoading" :data="userTableData" border stripe>
              <template #empty><el-empty description="该部门暂无用户" /></template>
              <el-table-column prop="user_name" label="用户名" min-width="120" />
              <el-table-column prop="user_nickname" label="昵称" min-width="100" />
              <el-table-column prop="user_employee_no" label="工号" width="100" />
              <el-table-column prop="user_position" label="职位" width="100" />
              <el-table-column label="主部门" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.is_primary" type="success" size="small">是</el-tag>
                  <span v-else>-</span>
                </template>
              </el-table-column>
              <el-table-column prop="join_status" label="状态" width="80" align="center">
                <template #default="{ row }">
                  <el-tag :type="row.join_status === 'active' ? 'success' : row.join_status === 'leave' ? 'danger' : 'warning'" size="small">
                    {{ row.join_status === 'active' ? '在职' : row.join_status === 'leave' ? '离职' : '挂起' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="160" align="center">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="handleSetPrimary(row)">
                    设为主部门
                  </el-button>
                  <el-button type="danger" link size="small" @click="handleRemoveUser(row)">
                    移除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </template>
          <template v-else>
            <el-empty description="请选择左侧部门" />
          </template>
        </div>
      </el-col>
    </el-row>

    <!-- 部门新增/编辑对话框 -->
    <el-dialog
      v-model="deptDialogVisible"
      :title="deptDialogTitle"
      width="500px"
      :close-on-click-modal="false"
      @closed="resetDeptForm"
    >
      <el-form ref="deptFormRef" :model="deptForm" :rules="deptRules" label-width="80px">
        <el-form-item label="部门名称" prop="name">
          <el-input v-model="deptForm.name" placeholder="请输入部门名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="部门编码" prop="code">
          <el-input v-model="deptForm.code" placeholder="请输入部门编码" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="所属公司" prop="company">
          <el-select v-model="deptForm.company" placeholder="请选择公司" style="width: 100%" :disabled="selectedCompany !== null">
            <el-option v-for="c in companyOptions" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="上级部门">
          <el-tree-select
            v-model="deptForm.parent"
            :data="treeData"
            :props="{ label: 'name', children: 'children', value: 'id' }"
            placeholder="请选择上级部门(留空为顶级)"
            check-strictly
            clearable
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="deptForm.sort" :min="0" :max="9999" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="deptForm.status" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deptDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="deptSubmitLoading" @click="handleDeptSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加用户对话框 -->
    <el-dialog v-model="addUserVisible" title="添加用户到部门" width="600px" :close-on-click-modal="false">
      <el-input v-model="userSearch" placeholder="搜索用户名/昵称" style="margin-bottom: 12px" @input="searchUsers" />
      <el-table
        v-loading="userSearchLoading"
        :data="availableUsers"
        border
        stripe
        max-height="350"
        @selection-change="handleUserSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="nickname" label="昵称" min-width="100" />
        <el-table-column prop="employee_no" label="工号" width="100" />
      </el-table>
      <template #footer>
        <el-button @click="addUserVisible = false">取消</el-button>
        <el-button type="primary" :loading="addUserLoading" @click="handleAddUsers">确定添加</el-button>
      </template>
    </el-dialog>

    <!-- 部门管理员对话框 -->
    <el-dialog v-model="adminVisible" title="部门管理员" width="500px" :close-on-click-modal="false">
      <div style="margin-bottom: 12px">
        <span>当前部门管理员：</span>
      </div>
      <el-table v-loading="adminLoading" :data="adminList" border stripe max-height="300">
        <template #empty><el-empty description="暂无管理员" /></template>
        <el-table-column prop="user_name" label="用户名" min-width="120" />
        <el-table-column prop="created_at" label="设置时间" min-width="160" />
        <el-table-column label="操作" width="100" align="center">
          <template #default="{ row }">
            <el-button type="danger" link size="small" @click="handleRemoveAdmin(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 16px">
        <el-select v-model="newAdminId" placeholder="搜索用户设为管理员" filterable remote :remote-method="searchAdmins" :loading="adminSearchLoading" style="width: 100%">
          <el-option v-for="u in adminUserOptions" :key="u.id" :label="u.username + (u.nickname ? ' (' + u.nickname + ')' : '')" :value="u.id" />
        </el-select>
        <el-button type="primary" style="margin-top: 8px" :disabled="!newAdminId" @click="handleAddAdmin">设为管理员</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getCompanies, getDepartmentTree, createDepartment, updateDepartment, deleteDepartment,
  getUserDepartments, assignUserDepartment, removeUserDepartment, setPrimaryDepartment,
  getDeptAdmins, assignDeptAdmin, removeDeptAdmin,
} from '@/api/org'
import { getUsers } from '@/api/users'

const treeRef = ref(null)
const treeLoading = ref(false)
const treeData = ref([])
const companyOptions = ref([])
const selectedCompany = ref(null)
const currentNode = ref(null)

// ── 部门树 ──
async function loadDeptTree() {
  treeLoading.value = true
  try {
    treeData.value = await getDepartmentTree(selectedCompany.value)
  } catch (err) {
    ElMessage.error('加载部门树失败')
  } finally {
    treeLoading.value = false
  }
}

function handleNodeClick(data) {
  currentNode.value = data
  loadDeptUsers(data.id)
}

// ── 用户列表 ──
const userLoading = ref(false)
const userTableData = ref([])

async function loadDeptUsers(deptId) {
  userLoading.value = true
  try {
    userTableData.value = await getUserDepartments({ department_id: deptId }) || []
  } catch (err) {
    userTableData.value = []
  } finally {
    userLoading.value = false
  }
}

async function handleRemoveUser(row) {
  try {
    await ElMessageBox.confirm(`确定从部门移除「${row.user_name}」吗？`, '确认', { type: 'warning' })
    await removeUserDepartment(row.id)
    ElMessage.success('移除成功')
    loadDeptUsers(currentNode.value.id)
  } catch (err) { /* cancelled or error */ }
}

async function handleSetPrimary(row) {
  try {
    await setPrimaryDepartment({ department_id: currentNode.value.id, user_id: row.user })
    ElMessage.success('已设为主部门')
    loadDeptUsers(currentNode.value.id)
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  }
}

// ── 添加用户 ──
const addUserVisible = ref(false)
const addUserLoading = ref(false)
const userSearch = ref('')
const userSearchLoading = ref(false)
const availableUsers = ref([])
const selectedUsers = ref([])

function showAddUserDialog() { addUserVisible.value = true; searchUsers() }
function handleUserSelectionChange(val) { selectedUsers.value = val }

async function searchUsers() {
  userSearchLoading.value = true
  try {
    const data = await getUsers({ search: userSearch.value, page_size: 100 })
    availableUsers.value = data.results || data.list || []
  } catch (err) {
    availableUsers.value = []
  } finally {
    userSearchLoading.value = false
  }
}

async function handleAddUsers() {
  if (selectedUsers.value.length === 0) {
    ElMessage.warning('请选择要添加的用户')
    return
  }
  addUserLoading.value = true
  try {
    const promises = selectedUsers.value.map(u =>
      assignUserDepartment({ user: u.id, department: currentNode.value.id, is_primary: false, status: 'active' })
        .catch(err => ({ error: err, user: u.username }))
    )
    const results = await Promise.all(promises)
    const errors = results.filter(r => r && r.error)
    if (errors.length > 0) {
      ElMessage.warning(`部分添加失败: ${errors.map(e => e.user).join(', ')}`)
    } else {
      ElMessage.success('添加成功')
    }
    addUserVisible.value = false
    selectedUsers.value = []
    loadDeptUsers(currentNode.value.id)
  } catch (err) {
    ElMessage.error(err.message || '添加失败')
  } finally {
    addUserLoading.value = false
  }
}

// ── 部门管理员 ──
const adminVisible = ref(false)
const adminLoading = ref(false)
const adminList = ref([])
const adminSearchLoading = ref(false)
const adminUserOptions = ref([])
const newAdminId = ref(null)

async function showDeptAdmins() {
  adminVisible.value = true
  newAdminId.value = null
  adminLoading.value = true
  try {
    adminList.value = await getDeptAdmins({ department_id: currentNode.value.id })
  } catch (err) {
    adminList.value = []
  } finally {
    adminLoading.value = false
  }
}

async function searchAdmins(query) {
  if (!query) { adminUserOptions.value = []; return }
  adminSearchLoading.value = true
  try {
    const data = await getUsers({ search: query, page_size: 20 })
    adminUserOptions.value = data.results || data.list || []
  } catch (err) {
    adminUserOptions.value = []
  } finally {
    adminSearchLoading.value = false
  }
}

async function handleAddAdmin() {
  if (!newAdminId.value) return
  try {
    await assignDeptAdmin({ user: newAdminId.value, department: currentNode.value.id })
    ElMessage.success('管理员设置成功')
    newAdminId.value = null
    showDeptAdmins()
  } catch (err) {
    ElMessage.error(err.message || '设置失败')
  }
}

async function handleRemoveAdmin(row) {
  try {
    await ElMessageBox.confirm('确定移除该管理员吗？', '确认', { type: 'warning' })
    await removeDeptAdmin(row.id)
    ElMessage.success('已移除')
    showDeptAdmins()
  } catch (err) { /* cancelled */ }
}

// ── 部门表单 ──
const deptDialogVisible = ref(false)
const deptDialogTitle = ref('新增部门')
const isDeptEdit = ref(false)
const deptEditId = ref(null)
const deptSubmitLoading = ref(false)
const deptFormRef = ref(null)
const deptForm = reactive({ name: '', code: '', company: null, parent: null, sort: 0, status: true })

const deptRules = {
  name: [{ required: true, message: '请输入部门名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入部门编码', trigger: 'blur' }],
  company: [{ required: true, message: '请选择公司', trigger: 'change' }],
}

function handleAddDept(parentNode) {
  isDeptEdit.value = false; deptEditId.value = null
  deptDialogTitle.value = '新增部门'
  deptForm.company = selectedCompany.value
  deptForm.parent = parentNode ? parentNode.id : null
  deptDialogVisible.value = true
}

function handleAddChildDept() {
  handleAddDept(currentNode.value)
}

function handleEditDept() {
  if (!currentNode.value) return
  isDeptEdit.value = true; deptEditId.value = currentNode.value.id
  deptDialogTitle.value = '编辑部门'
  deptForm.name = currentNode.value.name
  deptForm.code = currentNode.value.code
  deptForm.company = currentNode.value.company
  deptForm.parent = currentNode.value.parent
  deptForm.sort = currentNode.value.sort
  deptForm.status = currentNode.value.status
  deptDialogVisible.value = true
}

function resetDeptForm() {
  deptFormRef.value?.resetFields()
  deptForm.name = ''; deptForm.code = ''; deptForm.company = null; deptForm.parent = null; deptForm.sort = 0; deptForm.status = true
  deptEditId.value = null; isDeptEdit.value = false
}

async function handleDeptSubmit() {
  const valid = await deptFormRef.value.validate().catch(() => false)
  if (!valid) return
  deptSubmitLoading.value = true
  try {
    const payload = { name: deptForm.name, code: deptForm.code, company: deptForm.company, parent: deptForm.parent, sort: deptForm.sort, status: deptForm.status }
    if (isDeptEdit.value) {
      await updateDepartment(deptEditId.value, payload)
      ElMessage.success('部门更新成功')
    } else {
      await createDepartment(payload)
      ElMessage.success('部门创建成功')
    }
    deptDialogVisible.value = false
    loadDeptTree()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally {
    deptSubmitLoading.value = false
  }
}

async function handleDeleteDept() {
  if (!currentNode.value) return
  try {
    await ElMessageBox.confirm(`确定要删除部门「${currentNode.value.name}」吗？`, '删除确认', { type: 'warning' })
    await deleteDepartment(currentNode.value.id)
    ElMessage.success('部门删除成功')
    currentNode.value = null
    userTableData.value = []
    loadDeptTree()
  } catch (err) { /* cancelled */ }
}

onMounted(async () => {
  const data = await getCompanies({ page_size: 999 })
  companyOptions.value = data.results || data.list || []
})
</script>

<style scoped>
.dept-container { height: calc(100vh - 100px); }
.dept-tree-panel { background: #fff; border-radius: 4px; padding: 12px; height: 100%; display: flex; flex-direction: column; }
.tree-header { margin-bottom: 12px; }
.tree-body { flex: 1; overflow-y: auto; }
.tree-node { display: flex; justify-content: space-between; width: 100%; }
.tree-node-count { color: #909399; font-size: 12px; }
.tree-actions { padding-top: 8px; border-top: 1px solid #ebeef5; display: flex; gap: 8px; }
.dept-detail-panel { background: #fff; border-radius: 4px; padding: 16px; height: 100%; overflow-y: auto; }
.detail-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.detail-title { font-size: 16px; font-weight: bold; }
</style>
