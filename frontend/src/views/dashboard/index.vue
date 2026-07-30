<template>
  <div class="dashboard">
    <h2 class="welcome">欢迎回来，{{ userStore.userInfo?.nickname || userStore.userInfo?.username }}</h2>

    <el-row :gutter="20">
      <!-- 用户信息卡片 -->
      <el-col :span="12">
        <el-card class="user-card">
          <template #header><span>我的信息</span></template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户名">{{ userStore.userInfo?.username }}</el-descriptions-item>
            <el-descriptions-item label="昵称">{{ userStore.userInfo?.nickname || '-' }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ userStore.userInfo?.phone || '未绑定' }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ userStore.userInfo?.email || '未绑定' }}</el-descriptions-item>
            <el-descriptions-item label="职位">{{ userStore.userInfo?.position || '-' }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ userStore.userInfo?.date_joined || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <!-- 快捷入口 -->
      <el-col :span="12">
        <el-card class="quick-card">
          <template #header><span>快捷入口</span></template>
          <div class="quick-grid">
            <div class="quick-item" @click="$router.push('/usercenter')">
              <el-icon :size="32"><User /></el-icon>
              <span>个人中心</span>
            </div>
            <div class="quick-item" @click="$router.push('/usercenter')" style="--tab: 'security'">
              <el-icon :size="32"><Lock /></el-icon>
              <span>安全设置</span>
            </div>
            <template v-if="isAdmin">
              <div class="quick-item" @click="$router.push('/system/users')">
                <el-icon :size="32"><Setting /></el-icon>
                <span>用户管理</span>
              </div>
              <div class="quick-item" @click="$router.push('/org/departments')">
                <el-icon :size="32"><OfficeBuilding /></el-icon>
                <span>组织架构</span>
              </div>
            </template>
          </div>
        </el-card>

        <!-- 系统信息 -->
        <el-card class="sys-card">
          <template #header><span>系统信息</span></template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统名称">{{ appStore.config['sys.name'] || '锦程企业管控平台' }}</el-descriptions-item>
            <el-descriptions-item label="当前时间">{{ now }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/store/user'
import { useAppStore } from '@/store/app'
import { usePermissionStore } from '@/store/permission'
import { User, Lock, Setting, OfficeBuilding } from '@element-plus/icons-vue'

const userStore = useUserStore()
const appStore = useAppStore()
const permissionStore = usePermissionStore()

const now = ref('')
const isAdmin = computed(() =>
  permissionStore.hasPermission('sys:user:list')
)

onMounted(() => {
  now.value = new Date().toLocaleString('zh-CN')
})
</script>

<style scoped>
.dashboard { max-width: 1000px; }
.welcome { font-size: 22px; margin-bottom: 24px; color: #303133; }
.quick-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.quick-item {
  display: flex; flex-direction: column; align-items: center; gap: 8px;
  padding: 20px; border-radius: 8px; cursor: pointer;
  transition: background 0.2s; color: #606266; border: 1px solid #ebeef5;
}
.quick-item:hover { background: #ecf5ff; color: #409eff; border-color: #d9ecff; }
.sys-card { margin-top: 16px; }
.user-card { margin-bottom: 0; }
</style>
