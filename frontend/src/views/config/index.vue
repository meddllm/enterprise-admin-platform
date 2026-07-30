<template>
  <div class="config-container">
    <div class="config-header">
      <el-button type="primary" @click="handleCreate">
        <el-icon style="margin-right: 4px"><Plus /></el-icon>
        新增配置
      </el-button>
    </div>

    <el-table v-loading="loading" :data="tableData" border stripe style="width: 100%">
      <template #empty>
        <el-empty description="暂无配置数据" />
      </template>

      <el-table-column prop="code" label="配置编码" min-width="160" />
      <el-table-column prop="name" label="配置名称" min-width="140" />
      <el-table-column prop="value" label="配置值" min-width="120" show-overflow-tooltip />
      <el-table-column label="类型" width="90" align="center">
        <template #default="{ row }">
          <el-tag size="small" :type="typeTagType(row.type)">{{ typeLabel(row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="dict_type_code" label="关联字典" width="110" align="center">
        <template #default="{ row }">
          <span v-if="row.dict_type_code">{{ row.dict_type_code }}</span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <DictTag dict-type="STATUS" :value="row.status ? '1' : '0'" />
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
      <el-table-column prop="updated_at" label="更新时间" min-width="160" />
      <el-table-column label="操作" width="180" fixed="right" align="center">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="config-pagination">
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
      :title="isEdit ? '编辑配置' : '新增配置'"
      width="560px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="配置编码" prop="code">
          <el-input v-model="form.code" placeholder="例如 sys.name" maxlength="64" show-word-limit :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="配置名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入配置名称" maxlength="128" show-word-limit />
        </el-form-item>
        <el-form-item label="配置值" prop="value">
          <template v-if="form.type === 'boolean'">
            <el-switch v-model="form.booleanValue" active-text="true" inactive-text="false" @change="v => form.value = String(v)" />
          </template>
          <template v-else-if="form.type === 'select' && form.dict_type_code">
            <DictSelect :dict-type="form.dict_type_code" v-model="form.value" style="width: 100%" />
          </template>
          <template v-else-if="form.type === 'upload'">
            <el-input v-model="form.value" placeholder="请输入文件路径或URL" />
          </template>
          <template v-else>
            <el-input v-model="form.value" :type="form.type === 'integer' ? 'number' : 'text'" :placeholder="form.type === 'integer' ? '请输入整数' : '请输入配置值'" />
          </template>
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type" :disabled="isEdit" style="width: 100%" @change="handleTypeChange">
            <el-option label="字符串" value="string" />
            <el-option label="整数" value="integer" />
            <el-option label="布尔" value="boolean" />
            <el-option label="下拉选择" value="select" />
            <el-option label="上传" value="upload" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联字典" v-if="form.type === 'select'">
          <el-select v-model="form.dict_type_code" placeholder="选择关联字典" clearable style="width: 100%">
            <el-option v-for="t in dictTypeOptions" :key="t.code" :label="`${t.name} (${t.code})`" :value="t.code" />
          </el-select>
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
import { getConfigs, createConfig, updateConfig, deleteConfig } from '@/api/system'
import { getDictTypes } from '@/api/dict'
import DictSelect from '@/components/DictSelect.vue'
import DictTag from '@/components/DictTag.vue'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const pagination = reactive({ page: 1, page_size: 10 })
const dictTypeOptions = ref([])

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ code: '', name: '', value: '', type: 'string', dict_type_code: '', status: true, remark: '', booleanValue: false })

const rules = {
  code: [{ required: true, message: '请输入配置编码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入配置名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

function typeLabel(type) {
  const map = { string: '字符串', integer: '整数', boolean: '布尔', select: '下拉', upload: '上传' }
  return map[type] || type
}

function typeTagType(type) {
  const map = { string: 'info', integer: 'warning', boolean: 'success', select: '', upload: 'danger' }
  return map[type] || 'info'
}

function handleTypeChange(type) {
  if (type === 'boolean') {
    form.booleanValue = form.value === 'true'
  }
  if (type !== 'select') form.dict_type_code = ''
}

async function fetchData() {
  loading.value = true
  try {
    const data = await getConfigs({ page: pagination.page, page_size: pagination.page_size })
    tableData.value = data.results || data.list || []
    total.value = data.total || 0
  } catch (err) {
    ElMessage.error(err.message || '获取配置列表失败')
  } finally { loading.value = false }
}

async function loadDictTypes() {
  try {
    const data = await getDictTypes({ page_size: 999 })
    dictTypeOptions.value = data.results || data.list || []
  } catch (e) { /* ignore */ }
}

function handlePageChange() { fetchData() }
function handleSizeChange() { pagination.page = 1; fetchData() }

function handleCreate() {
  isEdit.value = false; editId.value = null; dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true; editId.value = row.id
  form.code = row.code; form.name = row.name; form.value = row.value
  form.type = row.type; form.dict_type_code = row.dict_type_code || ''
  form.status = row.status; form.remark = row.remark || ''
  form.booleanValue = row.value === 'true'
  dialogVisible.value = true
}

function resetForm() {
  formRef.value?.resetFields()
  form.code = ''; form.name = ''; form.value = ''; form.type = 'string'
  form.dict_type_code = ''; form.status = true; form.remark = ''; form.booleanValue = false
  editId.value = null; isEdit.value = false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  // 安全类配置二次确认
  const securityCodes = ['sys.pwd_level', 'sys.login_retry', 'sys.lock_minutes', 'sys.session_max', 'sys.captcha_after', 'sys.data_scope']
  if (isEdit.value && securityCodes.includes(form.code)) {
    try {
      await ElMessageBox.confirm('此配置为安全类配置，修改后可能影响系统安全策略。确定要继续吗？', '安全配置变更确认', {
        confirmButtonText: '确认修改', cancelButtonText: '取消', type: 'warning'
      })
    } catch { return }
  }

  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateConfig(editId.value, { value: form.value, status: form.status, remark: form.remark })
      ElMessage.success('配置更新成功')
    } else {
      await createConfig({ code: form.code, name: form.name, value: form.value, type: form.type, dict_type_code: form.dict_type_code, status: form.status, remark: form.remark })
      ElMessage.success('配置创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally { submitLoading.value = false }
}

function handleDelete(row) {
  ElMessageBox.confirm(`确定要删除配置「${row.name}」吗？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    .then(async () => {
      try {
        await deleteConfig(row.id)
        ElMessage.success('删除成功')
        if (tableData.value.length === 1 && pagination.page > 1) pagination.page--
        fetchData()
      } catch (err) { ElMessage.error(err.message || '删除失败') }
    }).catch(() => {})
}

onMounted(() => { fetchData(); loadDictTypes() })
</script>

<style scoped>
.config-container { padding: 20px; }
.config-header { margin-bottom: 16px; }
.config-pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
