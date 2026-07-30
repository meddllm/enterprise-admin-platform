<template>
  <div class="login-container">
    <div class="login-card">
      <h2 class="login-title">{{ systemName }}</h2>
      <el-form ref="formRef" :model="form" :rules="rules" size="large">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            :prefix-icon="Lock"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item v-if="showCaptcha" prop="captcha_code">
          <div class="captcha-row">
            <el-input v-model="form.captcha_code" placeholder="验证码答案" style="flex:1" />
            <el-button @click="refreshCaptcha" :loading="captchaLoading" class="captcha-btn">
              {{ captchaQuestion }}
            </el-button>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleLogin" style="width:100%">
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { useAppStore } from '@/store/app'
import { usePermissionStore } from '@/store/permission'
import { login, getCaptcha, getUserInfo } from '@/api/account'
import { setRefreshToken } from '@/utils/auth'
import { ERROR_CODE } from '@/utils/constants'

const router = useRouter()
const userStore = useUserStore()
const appStore = useAppStore()
const permissionStore = usePermissionStore()

const systemName = ref('锦程企业管控平台')
const loading = ref(false)
const showCaptcha = ref(false)
const captchaQuestion = ref('')
const captchaId = ref(null)
const captchaLoading = ref(false)
const formRef = ref(null)
const lockTimer = ref(null)

const form = reactive({
  username: '',
  password: '',
  captcha_code: '',
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

onMounted(async () => {
  try {
    await appStore.loadConfig()
    if (appStore.config['sys.name']) {
      systemName.value = appStore.config['sys.name']
    }
  } catch (e) {
    /* ignore, config API may not be ready yet */
  }
})

onUnmounted(() => {
  if (lockTimer.value) clearInterval(lockTimer.value)
})

async function refreshCaptcha() {
  captchaLoading.value = true
  try {
    const data = await getCaptcha()
    captchaId.value = data.captcha_id
    captchaQuestion.value = data.question
  } catch (e) {
    /* ignore */
  } finally {
    captchaLoading.value = false
  }
}

async function handleLogin() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const { getDeviceId } = await import('@/utils/auth')
    const params = {
      username: form.username,
      password: form.password,
      device_id: getDeviceId(),
    }
    if (showCaptcha.value) {
      params.captcha_id = captchaId.value
      params.captcha_code = form.captcha_code
    }

    const data = await login(params)
    userStore.setToken(data.access)
    setRefreshToken(data.refresh)
    form.captcha_code = ''

    // Load user info and permissions
    const userInfo = await getUserInfo()
    userStore.userInfo = userInfo

    try {
      await permissionStore.loadPermissions()
    } catch (e) {
      /* Stage 2 */
    }

    router.push('/')
  } catch (e) {
    const code = e.code
    if (code === ERROR_CODE.CAPTCHA_REQUIRED) {
      showCaptcha.value = true
      form.captcha_code = ''
      await refreshCaptcha()
      ElMessage.warning('请完成验证码验证')
    } else if (code === ERROR_CODE.CAPTCHA_ERROR) {
      form.captcha_code = ''
      await refreshCaptcha()
      ElMessage.error('验证码错误')
    } else if (code === ERROR_CODE.ACCOUNT_LOCKED) {
      ElMessage.error(e.message)
      startLockCountdown(e.message)
    } else if (code === ERROR_CODE.UNAUTHENTICATED) {
      ElMessage.error('用户名或密码错误')
      form.password = ''
    } else {
      ElMessage.error(e.message || '登录失败')
    }
  } finally {
    loading.value = false
  }
}

function startLockCountdown(msg) {
  if (lockTimer.value) clearInterval(lockTimer.value)
  const match = msg.match(/(\d+)\s*秒/)
  if (!match) return
  let seconds = parseInt(match[1], 10)
  if (seconds <= 0) return

  ElMessage.warning(msg)
  lockTimer.value = setInterval(() => {
    seconds--
    if (seconds <= 0) {
      clearInterval(lockTimer.value)
      lockTimer.value = null
    }
  }, 1000)
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 400px;
  padding: 40px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}
.login-title {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
}
.captcha-row {
  display: flex;
  gap: 10px;
  width: 100%;
}
.captcha-btn {
  min-width: 120px;
  white-space: nowrap;
}
</style>
