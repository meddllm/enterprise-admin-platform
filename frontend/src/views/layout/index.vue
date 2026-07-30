<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-container">
        <span v-if="!isCollapse" class="logo-text">{{ appStore.config['sys.name'] || '锦程企业管控平台' }}</span>
        <span v-else class="logo-text-mini">管</span>
      </div>

      <el-menu
        :default-active="route.path"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <template #title>首页</template>
          </el-menu-item>
          <template v-for="menu in permissionStore.menus" :key="menu.id">
          <!-- 有子菜单 -->
          <el-sub-menu v-if="menu.children && menu.children.length" :index="menu.path || String(menu.id)">
            <template #title>
              <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
              <span>{{ menu.name }}</span>
            </template>
            <el-menu-item v-for="child in menu.children" :key="child.id" :index="child.path">
              <el-icon v-if="child.icon"><component :is="child.icon" /></el-icon>
              <span>{{ child.name }}</span>
            </el-menu-item>
          </el-sub-menu>
          <!-- 无子菜单 -->
          <el-menu-item v-else :index="menu.path">
            <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
            <template #title>{{ menu.name }}</template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <!-- 右侧主体 -->
    <el-container>
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
        </div>
        <div class="header-right">
          <!-- 部门切换 -->
          <el-select
            v-if="userStore.myDepartments.length > 0"
            v-model="userStore.currentDeptId"
            size="small"
            style="width:180px; margin-right:12px"
            placeholder="选择部门"
            @change="handleDeptChange"
          >
            <el-option
              v-for="d in userStore.myDepartments"
              :key="d.department_id"
              :label="d.department_name"
              :value="d.department_id"
            />
          </el-select>

          <!-- 用户下拉 -->
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" :src="headerAvatarUrl" />
              <span class="username">{{ userStore.userInfo?.nickname || userStore.userInfo?.username }}</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="usercenter">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/store/user'
import { useAppStore } from '@/store/app'
import { usePermissionStore } from '@/store/permission'
import { logout } from '@/api/account'
import { getMyDepartments } from '@/api/org'
import { removeRefreshToken } from '@/utils/auth'
import { Fold, Expand, HomeFilled } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appStore = useAppStore()
const permissionStore = usePermissionStore()

const isCollapse = ref(false)

const headerAvatarUrl = computed(() => {
  const av = userStore.userInfo?.avatar
  if (!av) return ''
  if (av.startsWith('data:') || av.startsWith('blob:')) return av
  const separator = av.includes('?') ? '&' : '?'
  return `${av}${separator}v=${userStore.avatarVersion || 0}`
})

onMounted(async () => {
  try { await appStore.loadConfig() } catch (e) { /* ignore */ }
  // 加载我的部门列表（用于部门切换器）
  try {
    const depts = await getMyDepartments()
    userStore.myDepartments = depts || []
    if (!userStore.currentDeptId && userStore.myDepartments.length > 0) {
      userStore.currentDeptId = userStore.myDepartments[0].department_id
    }
  } catch (e) { /* ignore */ }
})

function handleDeptChange(deptId) {
  // Reload permissions for the selected department context
  permissionStore.loadPermissions().catch(() => {})
}

async function handleCommand(command) {
  if (command === 'logout') {
    try { await logout() } catch (e) { /* ignore */ }
    userStore.logout()
    removeRefreshToken()
    router.push('/login')
  } else if (command === 'usercenter') {
    router.push('/usercenter')
  }
}
</script>

<style scoped>
.layout-container { height: 100vh; }
.layout-aside { background-color: #304156; overflow-y: auto; overflow-x: hidden; }
.logo-container { height: 60px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 18px; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.1); }
.logo-text { white-space: nowrap; }
.logo-text-mini { font-size: 20px; }
.layout-header { background: #fff; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #e6e6e6; padding: 0 20px; height: 60px; }
.header-left { display: flex; align-items: center; }
.collapse-btn { font-size: 20px; cursor: pointer; }
.header-right { display: flex; align-items: center; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.username { font-size: 14px; }
.layout-main { background: #f0f2f5; padding: 20px; }
</style>
