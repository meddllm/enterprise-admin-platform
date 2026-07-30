<template>
  <div class="dict-container">
    <div class="dict-header">
      <el-button type="primary" @click="handleCreate">
        <el-icon style="margin-right: 4px"><Plus /></el-icon>
        新增字典类型
      </el-button>
    </div>

    <el-table v-loading="loading" :data="tableData" border stripe style="width: 100%">
      <template #empty>
        <el-empty description="暂无字典类型数据" />
      </template>

      <el-table-column prop="code" label="类型编码" min-width="140" />
      <el-table-column prop="name" label="类型名称" min-width="140" />
      <el-table-column prop="entry_count" label="条目数量" width="100" align="center" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <DictTag dict-type="STATUS" :value="row.status ? '1' : '0'" />
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
      <el-table-column prop="created_at" label="创建时间" min-width="160" />
      <el-table-column label="操作" width="200" fixed="right" align="center">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button type="primary" link size="small" @click="$router.push(`/dict/entries?type=${row.code}&id=${row.id}`)">条目</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="dict-pagination">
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
      :title="isEdit ? '编辑字典类型' : '新增字典类型'"
      width="500px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="类型编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入类型编码" maxlength="50" show-word-limit :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="类型名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入类型名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" maxlength="200" show-word-limit />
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
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDictTypes, createDictType, updateDictType, deleteDictType } from '@/api/dict'
import DictTag from '@/components/DictTag.vue'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const pagination = reactive({ page: 1, page_size: 10 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ code: '', name: '', status: true, remark: '' })

const rules = {
  code: [{ required: true, message: '请输入类型编码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入类型名称', trigger: 'blur' }],
}

async function fetchData() {
  loading.value = true
  try {
    const data = await getDictTypes({ page: pagination.page, page_size: pagination.page_size })
    tableData.value = data.results || data.list || []
    total.value = data.total || 0
  } catch (err) {
    ElMessage.error(err.message || '获取字典类型失败')
  } finally { loading.value = false }
}

function handlePageChange() { fetchData() }
function handleSizeChange() { pagination.page = 1; fetchData() }

function handleCreate() { isEdit.value = false; editId.value = null; dialogVisible.value = true }
function handleEdit(row) {
  isEdit.value = true; editId.value = row.id
  form.code = row.code; form.name = row.name; form.status = row.status; form.remark = row.remark || ''
  dialogVisible.value = true
}
function resetForm() {
  formRef.value?.resetFields(); form.code = ''; form.name = ''; form.status = true; form.remark = ''
  editId.value = null; isEdit.value = false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    const payload = { code: form.code, name: form.name, status: form.status, remark: form.remark }
    if (isEdit.value) {
      await updateDictType(editId.value, payload)
      ElMessage.success('字典类型更新成功')
    } else {
      await createDictType(payload)
      ElMessage.success('字典类型创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally { submitLoading.value = false }
}

function handleDelete(row) {
  ElMessageBox.confirm(`确定要删除字典类型「${row.name}」吗？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    .then(async () => {
      try {
        await deleteDictType(row.id)
        ElMessage.success('删除成功')
        if (tableData.value.length === 1 && pagination.page > 1) pagination.page--
        fetchData()
      } catch (err) { ElMessage.error(err.message || '删除失败') }
    }).catch(() => {})
}

onMounted(() => { fetchData() })
</script>

<style scoped>
.dict-container { padding: 20px; }
.dict-header { margin-bottom: 16px; }
.dict-pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
