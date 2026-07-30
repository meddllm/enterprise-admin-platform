<template>
  <div class="uc-container">
    <el-row :gutter="20" style="height: 100%">
      <!-- 左侧导航 -->
      <el-col :span="5" style="height: 100%">
        <div class="uc-nav-panel">
          <div class="uc-nav-header">个人中心</div>
          <div
            v-for="item in navItems"
            :key="item.key"
            class="uc-nav-item"
            :class="{ active: activeTab === item.key }"
            @click="activeTab = item.key"
          >
            <el-icon v-if="item.icon" style="margin-right: 8px"><component :is="item.icon" /></el-icon>
            {{ item.label }}
          </div>
        </div>
      </el-col>

      <!-- 右侧内容 -->
      <el-col :span="19" style="height: 100%">
        <div class="uc-content-panel">
          <!-- 基本信息 -->
          <template v-if="activeTab === 'profile'">
            <div class="uc-section">
              <div class="uc-section-title">基本信息</div>
              <el-form ref="profileFormRef" :model="profileForm" label-width="90px" size="default" style="max-width: 560px">
                <el-form-item label="头像">
                  <el-upload
                    class="avatar-uploader"
                    :show-file-list="false"
                    :before-upload="beforeAvatarUpload"
                    :http-request="handleAvatarUpload"
                  >
                    <el-avatar :size="80" :src="avatarUrl" v-if="avatarUrl" />
                    <el-icon v-else class="avatar-uploader-icon" :size="80"><Plus /></el-icon>
                  </el-upload>
                </el-form-item>
                <el-form-item label="用户名">
                  <el-input :model-value="profileForm.username" disabled />
                </el-form-item>
                <el-form-item label="昵称">
                  <el-input v-model="profileForm.nickname" placeholder="请输入昵称" maxlength="50" />
                </el-form-item>
                <el-form-item label="工号">
                  <el-input :model-value="profileForm.employee_no" disabled />
                </el-form-item>
                <el-form-item label="职位">
                  <el-input :model-value="profileForm.position" disabled />
                </el-form-item>
                <el-form-item label="性别">
                  <DictSelect dict-type="SEX" v-model="profileForm.gender" />
                </el-form-item>
                <el-form-item label="生日">
                  <el-date-picker v-model="profileForm.birthday" type="date" placeholder="选择生日" value-format="YYYY-MM-DD" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="profileLoading" @click="handleSaveProfile">保存</el-button>
                </el-form-item>
              </el-form>
            </div>
          </template>

          <!-- 安全设置 -->
          <template v-if="activeTab === 'security'">
            <div class="uc-section">
              <div class="uc-section-title">修改密码</div>
              <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-width="100px" style="max-width: 480px">
                <el-form-item label="原密码" prop="old_password">
                  <el-input v-model="pwdForm.old_password" type="password" placeholder="请输入原密码" show-password />
                </el-form-item>
                <el-form-item label="新密码" prop="new_password">
                  <el-input v-model="pwdForm.new_password" type="password" placeholder="请输入新密码" show-password />
                </el-form-item>
                <el-form-item label="确认密码" prop="confirm_password">
                  <el-input v-model="pwdForm.confirm_password" type="password" placeholder="请再次输入新密码" show-password />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="pwdLoading" @click="handleChangePwd">修改密码</el-button>
                </el-form-item>
              </el-form>
            </div>

            <el-divider />

            <div class="uc-section">
              <div class="uc-section-title">绑定手机</div>
              <el-form :model="phoneForm" label-width="100px" style="max-width: 480px">
                <el-form-item label="手机号">
                  <el-input v-model="phoneForm.phone" placeholder="请输入手机号" maxlength="11" style="width: 240px" />
                  <el-button :disabled="phoneCountdown > 0" style="margin-left: 8px" @click="handleSendCode('phone')">
                    {{ phoneCountdown > 0 ? `${phoneCountdown}s` : '发送验证码' }}
                  </el-button>
                </el-form-item>
                <el-form-item label="验证码">
                  <el-input v-model="phoneForm.code" placeholder="请输入验证码" maxlength="6" style="width: 200px" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="phoneLoading" @click="handleBindPhone">绑定手机</el-button>
                </el-form-item>
              </el-form>
            </div>

            <el-divider />

            <div class="uc-section">
              <div class="uc-section-title">绑定邮箱</div>
              <el-form :model="emailForm" label-width="100px" style="max-width: 480px">
                <el-form-item label="邮箱">
                  <el-input v-model="emailForm.email" placeholder="请输入邮箱" style="width: 240px" />
                  <el-button :disabled="emailCountdown > 0" style="margin-left: 8px" @click="handleSendCode('email')">
                    {{ emailCountdown > 0 ? `${emailCountdown}s` : '发送验证码' }}
                  </el-button>
                </el-form-item>
                <el-form-item label="验证码">
                  <el-input v-model="emailForm.code" placeholder="请输入验证码" maxlength="6" style="width: 200px" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="emailLoading" @click="handleBindEmail">绑定邮箱</el-button>
                </el-form-item>
              </el-form>
            </div>
          </template>

          <!-- 在线设备 -->
          <template v-if="activeTab === 'devices'">
            <div class="uc-section">
              <div class="uc-section-title">在线设备</div>
              <el-table v-loading="deviceLoading" :data="deviceList" border stripe>
                <template #empty><el-empty description="暂无活跃设备" /></template>
                <el-table-column label="设备" min-width="240">
                  <template #default="{ row }">
                    <div>
                      <div>{{ row.user_agent || '未知设备' }}</div>
                      <div style="color: #909399; font-size: 12px">IP: {{ row.ip || '-' }}</div>
                    </div>
                  </template>
                </el-table-column>
                <el-table-column prop="login_time" label="登录时间" min-width="160" />
                <el-table-column label="状态" width="100" align="center">
                  <template #default="{ row }">
                    <el-tag v-if="row.is_current" type="success" size="small">当前设备</el-tag>
                    <el-tag v-else type="info" size="small">其他设备</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="120" align="center">
                  <template #default="{ row }">
                    <el-button
                      v-if="!row.is_current"
                      type="danger"
                      link
                      size="small"
                      @click="handleKickDevice(row)"
                    >
                      强制下线
                    </el-button>
                    <span v-else>-</span>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>

          <!-- 登录历史 -->
          <template v-if="activeTab === 'history'">
            <div class="uc-section">
              <div class="uc-section-title">登录历史</div>
              <el-table v-loading="historyLoading" :data="historyList" border stripe>
                <template #empty><el-empty description="暂无登录记录" /></template>
                <el-table-column prop="login_time" label="登录时间" min-width="160" />
                <el-table-column prop="ip" label="IP地址" width="140" />
                <el-table-column prop="user_agent" label="设备信息" min-width="200" show-overflow-tooltip />
                <el-table-column label="结果" width="80" align="center">
                  <template #default="{ row }">
                    <el-tag :type="row.result === 'success' ? 'success' : 'danger'" size="small">
                      {{ row.result === 'success' ? '成功' : '失败' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="fail_reason" label="失败原因" min-width="120" show-overflow-tooltip />
              </el-table>
              <div class="uc-pagination">
                <el-pagination
                  v-model:current-page="historyPage"
                  :page-size="20"
                  :total="historyTotal"
                  layout="total, prev, pager, next"
                  background
                  @current-change="loadHistory"
                />
              </div>
            </div>
          </template>

          <!-- 安全概览 -->
          <template v-if="activeTab === 'overview'">
            <div class="uc-section">
              <div class="uc-section-title">安全概览</div>
              <div class="security-score">
                <el-progress
                  type="dashboard"
                  :percentage="securityScore"
                  :color="scoreColor"
                  :stroke-width="12"
                  :width="160"
                >
                  <template #default>
                    <div class="score-text">
                      <div class="score-number">{{ securityScore }}</div>
                      <div class="score-label">安全评分</div>
                    </div>
                  </template>
                </el-progress>
                <div class="score-level">
                  <el-tag :type="levelType" size="large" effect="dark">
                    {{ levelLabel }}
                  </el-tag>
                </div>
              </div>

              <div class="security-items" v-loading="overviewLoading">
                <div
                  v-for="item in securityDetails"
                  :key="item.key"
                  class="security-item"
                >
                  <div class="si-icon">
                    <el-icon v-if="item.status === 'good'" style="color: #67C23A"><SuccessFilled /></el-icon>
                    <el-icon v-else-if="item.status === 'bad'" style="color: #F56C6C"><WarningFilled /></el-icon>
                    <el-icon v-else style="color: #E6A23C"><InfoFilled /></el-icon>
                  </div>
                  <div class="si-content">
                    <div class="si-label">{{ item.label }}</div>
                    <div class="si-desc">{{ item.desc }}</div>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, SuccessFilled, WarningFilled, InfoFilled, User, Lock, Monitor, Clock, Stamp } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { useRouter } from 'vue-router'
import {
  getProfile, updateProfile, uploadAvatar, changePassword, sendCode,
  bindPhone, bindEmail, getSecurityOverview,
  getDevices, kickDevice, getLoginHistory
} from '@/api/usercenter'
import DictSelect from '@/components/DictSelect.vue'

const router = useRouter()
const userStore = useUserStore()

const navItems = [
  { key: 'profile', label: '基本信息', icon: User },
  { key: 'security', label: '安全设置', icon: Lock },
  { key: 'devices', label: '在线设备', icon: Monitor },
  { key: 'history', label: '登录历史', icon: Clock },
  { key: 'overview', label: '安全概览', icon: Stamp },
]

const activeTab = ref('profile')

// 头像 URL（Django media 通过 Vite proxy /media 转发）
const avatarUrl = computed(() => {
  const av = profileForm.avatar
  if (!av) return ''
  if (av.startsWith('data:') || av.startsWith('blob:')) return av
  const separator = av.includes('?') ? '&' : '?'
  return `${av}${separator}v=${userStore.avatarVersion || 0}`
})

// ── 基本信息 ──
const profileFormRef = ref(null)
const profileLoading = ref(false)
const profileForm = reactive({
  username: '', nickname: '', phone: '', email: '',
  avatar: '', employee_no: '', position: '', gender: '0', birthday: ''
})

async function loadProfile() {
  try {
    const data = await getProfile()
    Object.assign(profileForm, data)
    userStore.updateUserInfo(data)
  } catch (err) { ElMessage.error('加载用户信息失败') }
}

function beforeAvatarUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImage) { ElMessage.error('只能上传图片文件'); return false }
  if (!isLt2M) { ElMessage.error('图片大小不能超过 2MB'); return false }
  return true
}

async function handleAvatarUpload(options) {
  try {
    const data = await uploadAvatar(options.file)
    Object.assign(profileForm, data)
    userStore.updateUserInfo(data)
    userStore.bumpAvatarVersion()
    options.onSuccess?.(data)
    ElMessage.success('头像更新成功')
  } catch (e) {
    options.onError?.(e)
    ElMessage.error('头像上传失败: ' + (e.response?.data?.message || e.message))
  }
}

async function handleSaveProfile() {
  profileLoading.value = true
  try {
    await updateProfile({
      nickname: profileForm.nickname,
      gender: profileForm.gender,
      birthday: profileForm.birthday,
    })
    ElMessage.success('资料保存成功')
  } catch (err) {
    ElMessage.error(err.message || '保存失败')
  } finally { profileLoading.value = false }
}

// ── 修改密码 ──
const pwdFormRef = ref(null)
const pwdLoading = ref(false)
const pwdForm = reactive({ old_password: '', new_password: '', confirm_password: '' })
const pwdRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [{ required: true, message: '请输入新密码', trigger: 'blur' }, { min: 6, message: '密码至少6位', trigger: 'blur' }],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: (_, v, cb) => v === pwdForm.new_password ? cb() : cb('两次输入的密码不一致') }
  ],
}

async function handleChangePwd() {
  const valid = await pwdFormRef.value.validate().catch(() => false)
  if (!valid) return
  pwdLoading.value = true
  try {
    await changePassword({ old_password: pwdForm.old_password, new_password: pwdForm.new_password })
    ElMessage.success('密码修改成功，请重新登录')
    setTimeout(() => {
      userStore.logout()
      router.push('/login')
    }, 1500)
  } catch (err) { ElMessage.error(err.message || '修改失败') } finally { pwdLoading.value = false }
}

// ── 验证码倒计时 ──
const phoneCountdown = ref(0)
const emailCountdown = ref(0)

function startCountdown(type) {
  const ref = type === 'phone' ? phoneCountdown : emailCountdown
  ref.value = 60
  const timer = setInterval(() => {
    ref.value--
    if (ref.value <= 0) clearInterval(timer)
  }, 1000)
}

async function handleSendCode(type) {
  const target = type === 'phone' ? phoneForm.phone : emailForm.email
  if (!target) { ElMessage.warning('请先输入' + (type === 'phone' ? '手机号' : '邮箱')); return }
  try {
    const data = await sendCode({ target })
    if (data?.debug_code) {
      ElMessage.success(`模拟验证码：${data.debug_code}，5分钟内有效`)
    } else {
      ElMessage.success(`验证码已发送至 ${target}`)
    }
    startCountdown(type)
  } catch (err) { ElMessage.error(err.message || '发送失败') }
}

// ── 绑定手机 ──
const phoneLoading = ref(false)
const phoneForm = reactive({ phone: '', code: '' })

async function handleBindPhone() {
  if (!phoneForm.phone || !phoneForm.code) { ElMessage.warning('请填写手机号和验证码'); return }
  phoneLoading.value = true
  try { await bindPhone({ phone: phoneForm.phone, code: phoneForm.code }); ElMessage.success('手机号绑定成功'); phoneForm.code = '' } catch (err) { ElMessage.error(err.message || '绑定失败') } finally { phoneLoading.value = false }
}

// ── 绑定邮箱 ──
const emailLoading = ref(false)
const emailForm = reactive({ email: '', code: '' })

async function handleBindEmail() {
  if (!emailForm.email || !emailForm.code) { ElMessage.warning('请填写邮箱和验证码'); return }
  emailLoading.value = true
  try { await bindEmail({ email: emailForm.email, code: emailForm.code }); ElMessage.success('邮箱绑定成功'); emailForm.code = '' } catch (err) { ElMessage.error(err.message || '绑定失败') } finally { emailLoading.value = false }
}

// ── 在线设备 ──
const deviceLoading = ref(false)
const deviceList = ref([])

async function loadDevices() {
  deviceLoading.value = true
  try { deviceList.value = await getDevices() || [] } catch (err) { deviceList.value = [] } finally { deviceLoading.value = false }
}

async function handleKickDevice(row) {
  try {
    await ElMessageBox.confirm('确定要将该设备强制下线吗？', '确认', { type: 'warning' })
    await kickDevice(row.device_id)
    ElMessage.success('设备已下线')
    loadDevices()
  } catch (err) { /* cancelled */ }
}

// ── 登录历史 ──
const historyLoading = ref(false)
const historyList = ref([])
const historyPage = ref(1)
const historyTotal = ref(0)

async function loadHistory() {
  historyLoading.value = true
  try {
    const data = await getLoginHistory({ page: historyPage.value })
    historyList.value = data.items || []
    historyTotal.value = data.total || 0
  } catch (err) { historyList.value = [] } finally { historyLoading.value = false }
}

// ── 安全概览 ──
const overviewLoading = ref(false)
const securityScore = ref(0)
const securityDetails = ref([])
const levelLabel = ref('')
const levelType = ref('info')

const scoreColor = computed(() => {
  if (securityScore.value >= 80) return '#67C23A'
  if (securityScore.value >= 40) return '#E6A23C'
  return '#F56C6C'
})

async function loadOverview() {
  overviewLoading.value = true
  try {
    const data = await getSecurityOverview()
    securityScore.value = data.score || 0
    securityDetails.value = data.details || []
    const levels = { high: { label: '高', type: 'success' }, medium: { label: '中', type: 'warning' }, low: { label: '低', type: 'danger' } }
    const l = levels[data.level] || { label: '未知', type: 'info' }
    levelLabel.value = l.label; levelType.value = l.type
  } catch (err) { /* ignore */ } finally { overviewLoading.value = false }
}

// ── 切换 Tab 时加载数据 ──
const dataLoaders = {
  profile: loadProfile,
  devices: loadDevices,
  history: loadHistory,
  overview: loadOverview,
}

const loadedTabs = new Set()

watch(activeTab, (tab) => {
  if (loadedTabs.has(tab)) return
  loadedTabs.add(tab)
  const loader = dataLoaders[tab]
  if (loader) loader()
})

onMounted(() => {
  loadedTabs.add('profile')
  loadProfile()
})
</script>

<style scoped>
.uc-container { height: calc(100vh - 100px); }
.uc-nav-panel { background: #fff; border-radius: 4px; overflow: hidden; }
.uc-nav-header { padding: 20px; font-size: 16px; font-weight: bold; border-bottom: 1px solid #ebeef5; }
.uc-nav-item { padding: 14px 20px; cursor: pointer; display: flex; align-items: center; color: #606266; transition: all 0.2s; border-left: 3px solid transparent; }
.uc-nav-item:hover { background: #f5f7fa; color: #409EFF; }
.uc-nav-item.active { background: #ecf5ff; color: #409EFF; border-left-color: #409EFF; font-weight: 500; }
.uc-content-panel { background: #fff; border-radius: 4px; padding: 24px; height: 100%; overflow-y: auto; }
.uc-section-title { font-size: 15px; font-weight: bold; margin-bottom: 20px; padding-bottom: 12px; border-bottom: 1px solid #ebeef5; }
.uc-pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
.avatar-uploader { cursor: pointer; }
.avatar-uploader-icon { border: 1px dashed #d9d9d9; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #c0c4cc; }
.avatar-uploader-icon:hover { border-color: #409EFF; }

.security-score { display: flex; align-items: center; gap: 30px; margin-bottom: 30px; }
.score-text { text-align: center; }
.score-number { font-size: 28px; font-weight: bold; }
.score-label { font-size: 12px; color: #909399; }
.score-level { font-size: 16px; }

.security-items { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }
.security-item { display: flex; align-items: flex-start; gap: 12px; padding: 16px; border: 1px solid #ebeef5; border-radius: 8px; }
.si-icon { font-size: 24px; margin-top: 2px; }
.si-label { font-weight: 500; margin-bottom: 4px; }
.si-desc { font-size: 13px; color: #909399; }
</style>
