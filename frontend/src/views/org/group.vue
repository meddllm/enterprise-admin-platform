<template>
  <div class="org-container">
    <div class="org-header">
      <el-button type="primary" @click="handleCreate">
        <el-icon style="margin-right: 4px"><Plus /></el-icon>
        新增集团
      </el-button>
    </div>

    <el-table
      v-loading="loading"
      :data="tableData"
      border
      stripe
      style="width: 100%"
    >
      <template #empty>
        <el-empty description="暂无集团数据" />
      </template>

      <el-table-column prop="name" label="集团名称" min-width="140" />
      <el-table-column prop="code" label="集团编码" min-width="120" />
      <el-table-column prop="short_name" label="简称" min-width="120" />
      <el-table-column prop="company_count" label="公司数量" width="100" align="center" />
      <el-table-column prop="sort" label="排序" width="80" align="center" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status ? 'success' : 'danger'" size="small">
            {{ row.status ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" min-width="160" />
      <el-table-column label="操作" width="180" fixed="right" align="center">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">
            编辑
          </el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="org-pagination">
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
      :title="isEdit ? '编辑集团' : '新增集团'"
      width="520px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="集团名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入集团名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="集团编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入集团编码" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="简称">
          <el-input v-model="form.short_name" placeholder="请输入简称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" :max="9999" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getGroups, createGroup, updateGroup, deleteGroup } from '@/api/org'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const pagination = reactive({ page: 1, page_size: 10 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ name: '', code: '', short_name: '', sort: 0, status: true })

const rules = {
  name: [{ required: true, message: '请输入集团名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入集团编码', trigger: 'blur' }],
}

async function fetchData() {
  loading.value = true
  try {
    const data = await getGroups({ page: pagination.page, page_size: pagination.page_size })
    tableData.value = data.results || data.list || []
    total.value = data.total || 0
  } catch (err) {
    ElMessage.error(err.message || '获取集团列表失败')
  } finally {
    loading.value = false
  }
}

function handlePageChange() { fetchData() }
function handleSizeChange() { pagination.page = 1; fetchData() }

function handleCreate() {
  isEdit.value = false; editId.value = null; dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true; editId.value = row.id
  form.name = row.name; form.code = row.code
  form.short_name = row.short_name || ''; form.sort = row.sort; form.status = row.status
  dialogVisible.value = true
}

function resetForm() {
  formRef.value?.resetFields()
  form.name = ''; form.code = ''; form.short_name = ''; form.sort = 0; form.status = true
  editId.value = null; isEdit.value = false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    const payload = { name: form.name, code: form.code, short_name: form.short_name, sort: form.sort, status: form.status }
    if (isEdit.value) {
      await updateGroup(editId.value, payload)
      ElMessage.success('集团更新成功')
    } else {
      await createGroup(payload)
      ElMessage.success('集团创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

function handleDelete(row) {
  ElMessageBox.confirm(`确定要删除集团「${row.name}」吗？删除后不可恢复。`, '删除确认', {
    confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning'
  }).then(async () => {
    try {
      await deleteGroup(row.id)
      ElMessage.success('集团删除成功')
      if (tableData.value.length === 1 && pagination.page > 1) pagination.page--
      fetchData()
    } catch (err) {
      ElMessage.error(err.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => { fetchData() })
</script>

<style scoped>
.org-container { padding: 20px; }
.org-header { margin-bottom: 16px; }
.org-pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
