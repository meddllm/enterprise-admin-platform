<template>
  <div class="dict-container">
    <div class="dict-header">
      <div class="header-left">
        <el-button type="default" @click="$router.push('/dict/types')">
          <el-icon><ArrowLeft /></el-icon> 返回字典类型
        </el-button>
        <el-select
          v-model="filterDictTypeId"
          placeholder="按字典类型筛选"
          clearable
          style="width: 200px; margin-left: 12px"
          @change="fetchData"
        >
          <el-option v-for="t in typeOptions" :key="t.id" :label="`${t.name} (${t.code})`" :value="t.id" />
        </el-select>
      </div>
      <el-button type="primary" @click="handleCreate">
        <el-icon style="margin-right: 4px"><Plus /></el-icon>
        新增条目
      </el-button>
    </div>

    <el-table v-loading="loading" :data="tableData" border stripe style="width: 100%">
      <template #empty>
        <el-empty description="暂无字典条目" />
      </template>
      <el-table-column prop="code" label="条目编码" min-width="120" />
      <el-table-column prop="label" label="条目标签" min-width="120" />
      <el-table-column label="类型" min-width="120">
        <template #default="{ row }">
          <span v-if="row.dict_type_name">{{ row.dict_type_name }}</span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="sort" label="排序" width="80" align="center" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <DictTag dict-type="STATUS" :value="row.status ? '1' : '0'" />
        </template>
      </el-table-column>
      <el-table-column prop="css_class" label="CSS样式" width="100" align="center">
        <template #default="{ row }">
          <el-tag v-if="row.css_class" :type="row.css_class" size="small">{{ row.css_class }}</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
      <el-table-column label="操作" width="180" fixed="right" align="center">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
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
      :title="isEdit ? '编辑条目' : '新增条目'"
      width="500px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="所属类型" prop="dict_type">
          <el-select v-model="form.dict_type" placeholder="请选择字典类型" style="width: 100%" :disabled="!!filterDictTypeId">
            <el-option v-for="t in typeOptions" :key="t.id" :label="`${t.name} (${t.code})`" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="条目编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入条目编码" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="条目标签" prop="label">
          <el-input v-model="form.label" placeholder="请输入条目标签" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" :max="9999" />
        </el-form-item>
        <el-form-item label="CSS样式">
          <el-select v-model="form.css_class" placeholder="可选" clearable>
            <el-option label="success (绿色)" value="success" />
            <el-option label="warning (橙色)" value="warning" />
            <el-option label="danger (红色)" value="danger" />
            <el-option label="info (灰色)" value="info" />
            <el-option label="primary (蓝色)" value="primary" />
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
import { useRoute } from 'vue-router'
import { Plus, ArrowLeft } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDictEntries, createDictEntry, updateDictEntry, deleteDictEntry } from '@/api/dict'
import { getDictTypes } from '@/api/dict'
import DictTag from '@/components/DictTag.vue'

const route = useRoute()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const pagination = reactive({ page: 1, page_size: 10 })
const typeOptions = ref([])
const filterDictTypeId = ref(null)

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ dict_type: null, code: '', label: '', sort: 0, css_class: '', status: true, remark: '' })

const rules = {
  dict_type: [{ required: true, message: '请选择字典类型', trigger: 'change' }],
  code: [{ required: true, message: '请输入条目编码', trigger: 'blur' }],
  label: [{ required: true, message: '请输入条目标签', trigger: 'blur' }],
}

async function loadTypes() {
  try {
    const data = await getDictTypes({ page_size: 999 })
    typeOptions.value = data.results || data.list || []
  } catch (e) { /* ignore */ }
}

async function fetchData() {
  loading.value = true
  try {
    const params = { page: pagination.page, page_size: pagination.page_size }
    if (filterDictTypeId.value) params.dict_type_id = filterDictTypeId.value
    const data = await getDictEntries(params)
    tableData.value = data.results || data.list || []
    total.value = data.total || 0
  } catch (err) {
    ElMessage.error(err.message || '获取字典条目失败')
  } finally { loading.value = false }
}

function handlePageChange() { fetchData() }
function handleSizeChange() { pagination.page = 1; fetchData() }

function handleCreate() {
  isEdit.value = false; editId.value = null
  form.dict_type = filterDictTypeId.value || null
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true; editId.value = row.id
  form.dict_type = row.dict_type; form.code = row.code; form.label = row.label
  form.sort = row.sort; form.css_class = row.css_class || ''; form.status = row.status; form.remark = row.remark || ''
  dialogVisible.value = true
}

function resetForm() {
  formRef.value?.resetFields()
  form.dict_type = null; form.code = ''; form.label = ''; form.sort = 0; form.css_class = ''; form.status = true; form.remark = ''
  editId.value = null; isEdit.value = false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    const payload = { dict_type: form.dict_type, code: form.code, label: form.label, sort: form.sort, css_class: form.css_class, status: form.status, remark: form.remark }
    if (isEdit.value) {
      await updateDictEntry(editId.value, payload)
      ElMessage.success('条目更新成功')
    } else {
      await createDictEntry(payload)
      ElMessage.success('条目创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  } finally { submitLoading.value = false }
}

function handleDelete(row) {
  ElMessageBox.confirm(`确定要删除条目「${row.label}」吗？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    .then(async () => {
      try {
        await deleteDictEntry(row.id)
        ElMessage.success('删除成功')
        if (tableData.value.length === 1 && pagination.page > 1) pagination.page--
        fetchData()
      } catch (err) { ElMessage.error(err.message || '删除失败') }
    }).catch(() => {})
}

onMounted(() => {
  loadTypes()
  // 支持从 type.vue 跳转过来时预设筛选
  if (route.query.id) filterDictTypeId.value = Number(route.query.id)
  fetchData()
})
</script>

<style scoped>
.dict-container { padding: 20px; }
.dict-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.header-left { display: flex; align-items: center; }
.dict-pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
