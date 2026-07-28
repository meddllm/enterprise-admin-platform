#!/usr/bin/env python
"""Generate the complete implementation plan markdown."""
PLAN = r"docs\superpowers\plans\2026-07-28-enterprise-management-system-plan.md"

SECTIONS = []

# ===== HEADER =====
SECTIONS.append(r"""
# 企业级后台管理系统 - 实施计划

> **For agentic workers:** Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建企业级后台管理系统 —— 身份认证、RBAC 权限、组织架构、数据字典、系统配置、用户中心。

**Architecture:** Django 4.2 LTS + DRF REST API，Vue 3 + Element Plus SPA，Django 模板 serve Vue dist。MySQL 8.0 + Redis。

**Tech Stack:** Django 4.2, DRF, simplejwt, django-redis, Vue 3 Composition API, Element Plus, Vite, Pinia, Vue Router 4, Axios

## Global Constraints

- API 响应统一格式：`{ "code": 200, "data": {...}, "message": "..." }`，所有 API `/api/` 前缀
- 错误码：40000-40099 参数, 40100-40199 认证, 40300-40399 权限, 40400-40499 资源, 50000-50099 服务器
- 前端强制使用 Axios 封装层，禁止直接调用 fetch/axios
- 按钮级权限统一 `v-permission` 指令
- 数据库 InnoDB + utf8mb4；密码等敏感字段日志脱敏
- Django Admin 注册所有 Model

---

## Stage 0: 基础框架搭建 (9 tasks)

### T0.1: Django 项目脚手架与依赖

**Files:** `backend/manage.py`, `backend/config/__init__.py|wsgi.py|asgi.py|urls.py`, `backend/requirements.txt`, `backend/apps/__init__.py`, `backend/utils/__init__.py`

- [ ] `mkdir -p backend/config/settings backend/apps backend/utils backend/logs backend/media backend/static`
- [ ] `backend/requirements.txt`：Django==4.2.16, djangorestframework==3.15.2, djangorestframework-simplejwt==5.3.1, django-cors-headers==4.4.0, django-filter==24.3, mysqlclient==2.2.4, django-redis==5.4.0, Pillow==10.4.0, drf-spectacular==0.27.2
- [ ] `pip install -r backend/requirements.txt`
- [ ] 编写 `manage.py`（标准 Django 入口，DJANGO_SETTINGS_MODULE=config.settings.dev）
- [ ] 编写 `config/urls.py`：`path('admin/', admin.site.urls), path('api/', include('apps.core.urls'))`
- [ ] 验证：`cd backend && python manage.py check`

### T0.2: Django Settings (base/dev/prod)

**Files:** `backend/config/settings/__init__.py`, `base.py`, `dev.py`, `prod.py`

- [ ] `__init__.py`：`from .base import *`
- [ ] `base.py` — INSTALLED_APPS 含 django内置 + DRF/simplejwt/corsheaders/django-filter/spectacular + 7个本地app；MIDDLEWARE 含 CorsHeaders→Security→Session→Common→Csrf→Auth→Messages→XFrame→**RequestLog→Auth→ExceptionHandler**；AUTH_USER_MODEL='account.UserProfile'；LANGUAGE_CODE='zh-hans'；TIME_ZONE='Asia/Shanghai'；REST_FRAMEWORK 配置 JWT认证+StandardPagination+custom_exception_handler；SIMPLE_JWT ACCESS_TOKEN 30min/REFRESH_TOKEN 7d；CACHES django-redis localhost:6379/0；LOGGING app.log+audit.log TimedRotatingFileHandler 保留90天
- [ ] `dev.py`：DEBUG=True, ALLOWED_HOSTS=['*'], MySQL 127.0.0.1 enterprise_dev, CORS_ALLOW_ALL_ORIGINS=True
- [ ] `prod.py`：DEBUG=False, 数据库和CORS从环境变量读取
- [ ] 验证：`cd backend && mkdir -p logs && python manage.py check`

### T0.3: Core App — 错误码 + 统一响应 + 分页

**Files:** `backend/apps/core/__init__.py`, `apps.py`, `error_codes.py`, `response.py`, `pagination.py`, `urls.py`

- [ ] `error_codes.py` — ErrorCode 类：SUCCESS=200, PARAM_REQUIRED=40001, PARAM_INVALID=40002, PARAM_FORMAT_ERROR=40003, UNAUTHENTICATED=40100, TOKEN_EXPIRED=40101, TOKEN_KICKED=40102, TOKEN_INVALID=40103, ACCOUNT_LOCKED=40104, CAPTCHA_REQUIRED=40105, CAPTCHA_ERROR=40106, PERMISSION_DENIED=40300, DATA_SCOPE_DENIED=40301, NOT_FOUND=40400, INTERNAL_ERROR=50000
- [ ] `response.py` — ApiResponse 类：`success(data, message)`, `error(code, message, data, http_code)` → 返回 `Response({'code','data','message'})`
- [ ] `pagination.py` — StandardPagination：page_size=20, page_size_query_param='page_size', max_page_size=100
- [ ] `urls.py` — 空 urlpatterns

### T0.4: Core App — 自定义异常 & DRF 异常处理器

**Files:** `backend/apps/core/exceptions.py`

- [ ] BusinessException 类：`__init__(self, code, message, data=None)`
- [ ] custom_exception_handler(exc, context)：DRF异常→映射到业务错误码(ValidationError→40002, NotAuthenticated→40100, PermissionDenied→40300, NotFound→40400)；BusinessException→直接返回；未处理→50000+日志

### T0.5: 中间件 — 异常兜底 + 请求日志

**Files:** `backend/apps/core/middleware/__init__.py`, `exception_handler.py`, `request_log.py`

- [ ] ExceptionHandlerMiddleware：`process_exception` 返回 `{code:50000, message:'系统内部错误'}`, DEBUG=True时附带traceback
- [ ] RequestLogMiddleware：记录 [method] path | user=X | duration=Yms，POST/PUT/PATCH 请求体中的 password/token 等字段脱敏为 `***`

### T0.6: JWT 鉴权中间件

**Files:** `backend/apps/core/middleware/auth.py`

- [ ] AuthMiddleware：白名单 `/api/auth/login/`, `/api/auth/captcha/`, `/api/auth/refresh/`, `/api/public/config/` 跳过；非 `/api/` 路径跳过；从 Authorization header 提取 Bearer token → simplejwt AccessToken 验证 → 附加 request.user_id 和 request.device_id；验证失败返回 40100/40101

### T0.7: Vue 3 + Vite 项目初始化

- [ ] `npm create vite@latest frontend -- --template vue` → `cd frontend && npm install`
- [ ] `cd frontend && npm install vue-router@4 pinia axios element-plus @element-plus/icons-vue && npm install -D sass`
- [ ] `vite.config.js`：`@` alias + `/api` proxy → `http://127.0.0.1:8000`
- [ ] `src/main.js`：createApp→use(pinia)→use(router)→use(ElementPlus, {locale:zhCn})→全局注册ElementPlus图标→mount

### T0.8: 前端 Axios 封装 + Pinia Stores + Router

**Files:** `frontend/src/api/request.js`, `frontend/src/utils/auth.js|constants.js`, `frontend/src/store/user.js|app.js|permission.js`, `frontend/src/router/index.js`

- [ ] `utils/auth.js`：getRefreshToken/setRefreshToken/removeRefreshToken(localStorage), getDeviceId(crypto.randomUUID)
- [ ] `utils/constants.js`：ERROR_CODE 枚举 + PAGE_SIZE_OPTIONS
- [ ] `api/request.js`：axios 实例 baseURL='/api'；请求拦截器附加 Authorization Bearer；响应拦截器 code=200→解包data / code=40101→自动刷token+重放（并发排队机制）/ code=40102→logout+提示"被踢下线" / 其他→ElMessage.error
- [ ] `store/user.js`：accessToken, userInfo, currentDeptId, myDepartments, isLoggedIn(getter), setToken(), logout()
- [ ] `store/app.js`：config{}, dictCache{}, loadConfig(), loadDict(typeCode)
- [ ] `store/permission.js`：permissions[], menus[], hasPermission(code), loadPermissions()
- [ ] `router/index.js`：routes `/login` + `/`(Layout+children)；beforeEach 未登录→/login，已登录→加载权限

### T0.9: Django Serve Vue 静态资源

- [ ] `backend/templates/index.html`：`{% load static %}` → 引用前端dist产物
- [ ] `config/urls.py` 添加 SPA fallback：`re_path(r'^(?!api/|admin/).*$', TemplateView.as_view(template_name='index.html'))`
- [ ] `STATICFILES_DIRS` 添加前端dist目录
- [ ] **验证：** `python manage.py check` ✓ → `npm run build` ✓ → Django serve localhost:8000 可见页面 ✓

---

## Stage 1: 身份会话管理 (6 tasks)

### T1.1: UserProfile 模型

**Files:** `backend/apps/account/__init__.py`, `apps.py`, `models.py`, `admin.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class UserProfile(AbstractUser):
    nickname = models.CharField('昵称', max_length=64, blank=True)
    phone = models.CharField('手机号', max_length=11, blank=True, unique=True, null=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True)
    employee_no = models.CharField('工号', max_length=32, blank=True)
    position = models.CharField('职位', max_length=64, blank=True)
    birthday = models.DateField('生日', null=True, blank=True)
    gender = models.CharField('性别', max_length=1, choices=[('0','未知'),('1','男'),('2','女')], default='0')
    status = models.BooleanField('启用', default=True)
    class Meta: db_table = 'sys_user'; verbose_name = '用户'; verbose_name_plural = verbose_name
```

- [ ] `python manage.py makemigrations account && python manage.py migrate`

### T1.2: Device + LoginLog 模型

**Files:** 追加到 `backend/apps/account/models.py`

```python
class Device(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='devices')
    device_id = models.CharField('设备ID', max_length=64, unique=True)
    refresh_token = models.TextField('RefreshToken', blank=True)
    ip = models.GenericIPAddressField('登录IP', blank=True, null=True)
    user_agent = models.TextField('UserAgent', blank=True)
    login_time = models.DateTimeField('登录时间', auto_now_add=True)
    is_active = models.BooleanField('活跃', default=True)
    class Meta: db_table = 'sys_device'; verbose_name = '登录设备'; ordering = ['-login_time']

class LoginLog(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='login_logs', null=True)
    username = models.CharField('用户名', max_length=150)
    ip = models.GenericIPAddressField('IP', blank=True, null=True)
    user_agent = models.TextField('UA', blank=True)
    login_time = models.DateTimeField('登录时间', auto_now_add=True)
    result = models.CharField('结果', max_length=32)
    fail_reason = models.CharField('失败原因', max_length=255, blank=True)
    class Meta: db_table = 'sys_login_log'; verbose_name = '登录日志'
```

- [ ] `python manage.py makemigrations account && python manage.py migrate`

### T1.3: TokenService + SecurityService

**Files:** `backend/apps/account/services.py`

- [ ] **TokenService** — `create_tokens(user, device_id, ip, ua)`：生成 JWT → 保存/更新Device → 检查在线设备上限(从Redis读sys.session_max, 默认3)→超限则踢最早设备(标记is_active=False) → 返回{access, refresh}；`refresh_access(refresh_str, device_id)`：验证设备活跃→返回新access+refresh；`revoke_device(user, device_id)`：标记设备失效
- [ ] **SecurityService** — `validate_password(password, level)`：level 1>=6位, 2>=8位+数字+字母, 3>=10位+大小写+数字+特殊字符；`check_lockout(username)`：查Redis fail计数, >=5次锁15分钟, >=10次锁2小时, 返回(is_locked, remaining_seconds)；`record_fail/clear_fail(username)`：Redis计数操作；`should_show_captcha(username)`：失败次数>=sys.captcha_after(默认3)则显示；`generate_captcha()`：随机数学题 a+b/a-b, 答案存Redis 5分钟

### T1.4: Auth Views (Login / Refresh / Logout / Captcha / UserInfo)

**Files:** `backend/apps/account/serializers.py`, `views.py`, `urls.py`

- [ ] `serializers.py`：LoginSerializer(username, password, captcha_id?, captcha_code?, device_id)；UserInfoSerializer(基础字段)
- [ ] `views.py`：
  - **LoginView**(AllowAny)：1.检查锁定→2.条件验证码→3.authenticate→4.生成tokens→5.记录LoginLog→返回{access, refresh}
  - **TokenRefreshView**(AllowAny)：接收{refresh, device_id}→调用TokenService.refresh_access
  - **LogoutView**：调用TokenService.revoke_device
  - **UserInfoView**：返回当前用户信息
  - **CaptchaView**(AllowAny)：调用SecurityService.generate_captcha
- [ ] `urls.py`：路由注册 `auth/login/`, `auth/refresh/`, `auth/logout/`, `auth/captcha/`, `auth/userinfo/`
- [ ] 在 `config/urls.py` 中 include

### T1.5: 前端登录页

**Files:** `frontend/src/api/account.js`, `frontend/src/views/login/index.vue`

- [ ] `api/account.js`：login, refreshToken, logout, getCaptcha, getUserInfo
- [ ] `views/login/index.vue`：Element Plus 表单——用户名、密码、验证码（条件显示，数学题文字+答案输入框）；登录成功→setToken→loadUserInfo→loadPermissions→router.push('/')；40105→显示验证码并重新获取；40104→显示剩余锁定倒计时；40100→提示用户名密码错误

### T1.6: 前端 Layout 布局

**Files:** `frontend/src/views/layout/index.vue`

- el-container → el-aside(侧栏logo+菜单树由permissionStore.menus渲染) + el-header(折叠按钮+部门切换下拉+用户头像下拉) + el-main(router-view)
- 退出登录：调用logout API → clear token → router.push('/login')

**Stage 1 验证：** 登录→获取token→layout显示→刷新token→登出 ✓

---

## Stage 2: RBAC 权限 + 菜单管理 (8 tasks)

### T2.1: Permission 模型

**Files:** `backend/apps/rbac/__init__.py`, `apps.py`, `models.py`, `admin.py`

```python
class Permission(models.Model):
    code = models.CharField('权限编码', max_length=128, unique=True)    # sys:user:create
    name = models.CharField('权限名称', max_length=128)
    module = models.CharField('所属模块', max_length=64, blank=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_permission'; verbose_name = '权限'; ordering = ['code']
```

- [ ] `python manage.py makemigrations rbac && python manage.py migrate`

### T2.2: Role 模型 + Role-Permission M2M

```python
class Role(models.Model):
    name = models.CharField('角色名称', max_length=64, unique=True)
    code = models.CharField('角色编码', max_length=64, unique=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    permissions = models.ManyToManyField(Permission, blank=True, related_name='roles')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_role'; verbose_name = '角色'
```

### T2.3: Menu 模型

```python
class Menu(models.Model):
    TYPE_CHOICES = [('directory','目录'), ('menu','菜单'), ('button','按钮')]
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    name = models.CharField('菜单名称', max_length=64)
    path = models.CharField('路由路径', max_length=128, blank=True)
    component = models.CharField('组件路径', max_length=128, blank=True)
    icon = models.CharField('图标', max_length=64, blank=True)
    sort = models.IntegerField('排序', default=0)
    type = models.CharField('类型', max_length=16, choices=TYPE_CHOICES, default='menu')
    permission_code = models.CharField('权限编码', max_length=128, blank=True)
    visible = models.BooleanField('可见', default=True)
    keep_alive = models.BooleanField('缓存', default=False)
    status = models.BooleanField('启用', default=True)
    class Meta: db_table = 'sys_menu'; verbose_name = '菜单'; ordering = ['sort']
```

- [ ] `python manage.py makemigrations rbac && python manage.py migrate`

### T2.4: User-Role + User-Permission M2M

**Files:** 追加到 `backend/apps/account/models.py`

```python
# UserProfile 中添加:
roles = models.ManyToManyField('rbac.Role', blank=True, related_name='users', verbose_name='角色')
direct_permissions = models.ManyToManyField('rbac.Permission', blank=True, related_name='direct_users', verbose_name='直接权限')
```

- [ ] `python manage.py makemigrations account && python manage.py migrate`

### T2.5: PermissionService + 权限中间件升级

**Files:** `backend/apps/rbac/services.py`, 修改 `backend/apps/core/middleware/auth.py`

- [ ] `rbac/services.py`：
  - `PermissionService.get_user_permissions(user)`：遍历user.roles获取权限编码集合 + user.direct_permissions → 返回 set
  - `PermissionService.get_user_menus(user)`：获取所有status=True的菜单 → 构建树 → 过滤无权限的叶子节点 → 返回树
  - `PermissionService.has_permission(user, perm_code)`：检查用户是否有某权限
- [ ] 升级 AuthMiddleware：JWT 验证后查库获取 `request.user = UserProfile.objects.get(id=request.user_id)`，附加到 request

### T2.6: Role CRUD Views

**Files:** `backend/apps/rbac/views.py`, `serializers.py`, `urls.py`

- [ ] RoleViewSet(DRF ModelViewSet)：list/create/update/destroy
- [ ] `POST /api/rbac/roles/{id}/assign-permissions/`：接收 `{permission_ids: [1,2,3]}` → 更新角色权限
- [ ] `GET /api/rbac/permissions/`：返回所有权限列表（供角色分配页面使用）

### T2.7: Menu CRUD Views

**Files:** 追加到 `backend/apps/rbac/views.py`

- [ ] MenuViewSet：list(返回完整树，不分页)/create/update/destroy(递归检查子节点)
- [ ] `GET /api/rbac/menus/tree/`：返回带权限编码的完整菜单树（供角色管理页分配菜单）

### T2.8: 权限查询 + 前端对接

**Files:** 追加 `backend/apps/rbac/views.py`, `frontend/src/api/rbac.js`, `frontend/src/directives/permission.js`

- [ ] `GET /api/rbac/my-permissions/`：返回 `{permissions: ['sys:user:list',...], menus: [{id,name,path,icon,children}]}`
- [ ] `frontend/src/api/rbac.js`：getMyPermissions, getRoles, createRole, updateRole, deleteRole, assignPermissions, getMenus, createMenu, updateMenu, deleteMenu
- [ ] `frontend/src/directives/permission.js` — v-permission 指令：检查 permissionStore.hasPermission → 无权限则 removeChild
- [ ] 在 main.js 注册：`app.directive('permission', permission)`

### T2.9: 前端角色管理页 + 菜单管理页 + 用户管理页骨架

**Files:**
- `frontend/src/views/system/role/index.vue`：表格+分页+新增/编辑弹窗+权限分配抽屉（el-tree勾选，支持选中/半选）
- `frontend/src/views/system/menu/index.vue`：树形表格+新增/编辑节点弹窗
- `frontend/src/views/system/user/index.vue`：用户列表骨架（表格展示，阶段3补充组织绑定）

**Stage 2 验证：** 创建角色→分配权限→用户绑定角色→登录后菜单正确→v-permission指令控制按钮 ✓

---

## Stage 3: 组织架构 (5 tasks)

### T3.1: Group + Company + Department 模型

**Files:** `backend/apps/org/__init__.py`, `apps.py`, `models.py`, `admin.py`

```python
class Group(models.Model):
    name = models.CharField('名称', max_length=128); code = models.CharField('编码', max_length=64, unique=True)
    short_name = models.CharField('简称', max_length=64, blank=True)
    sort = models.IntegerField('排序', default=0); status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_group'; verbose_name = '集团'

class Company(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='companies')
    name = models.CharField('名称', max_length=128); code = models.CharField('编码', max_length=64, unique=True)
    short_name = models.CharField('简称', max_length=64, blank=True)
    sort = models.IntegerField('排序', default=0); status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_company'; verbose_name = '公司'; verbose_name_plural = '公司'

class Department(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='departments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    name = models.CharField('名称', max_length=128); code = models.CharField('编码', max_length=64, unique=True)
    sort = models.IntegerField('排序', default=0); status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_department'; verbose_name = '部门'
```

- [ ] `python manage.py makemigrations org && python manage.py migrate`

### T3.2: UserDepartment + DepartmentAdmin 模型

```python
class UserDepartment(models.Model):
    user = models.ForeignKey('account.UserProfile', on_delete=models.CASCADE, related_name='user_departments')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='user_departments')
    is_primary = models.BooleanField('主部门', default=False)
    status = models.CharField('状态', max_length=16, choices=[('active','在职'),('leave','离职'),('suspended','挂起')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_user_department'; unique_together = [('user','department')]; verbose_name = '用户部门关联'

class DepartmentAdmin(models.Model):
    user = models.ForeignKey('account.UserProfile', on_delete=models.CASCADE, related_name='managed_departments')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='admins')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: db_table = 'sys_department_admin'; unique_together = [('user','department')]; verbose_name = '部门管理员'
```

- [ ] `python manage.py makemigrations org && python manage.py migrate`

### T3.3: Group / Company / Department CRUD Views

**Files:** `backend/apps/org/views.py`, `serializers.py`, `urls.py`

- [ ] GroupViewSet：标准CRUD，删除前校验有关联公司则禁止
- [ ] CompanyViewSet：标准CRUD，删除前校验有关联部门则禁止
- [ ] DepartmentViewSet：标准CRUD，删除前校验有子部门或用户则禁止，提供tree action
- [ ] 序列化器支持嵌套（DepartmentSerializer含children递归）

### T3.4: User-Department 关联 + 部门管理员 Views

- [ ] `POST/DELETE /api/org/users/{id}/departments/`：用户部门关联管理
- [ ] `GET /api/org/my-departments/`：当前用户所属部门列表
- [ ] `POST/DELETE /api/org/departments/{id}/admins/`：部门管理员设置
- [ ] `GET /api/org/departments/{id}/users/`：部门用户列表（部门管理员只能查管辖范围）

### T3.5: 前端组织架构页面 + OrgTree 组件

**Files:** `frontend/src/api/org.js`, `frontend/src/views/org/group.vue|company.vue|department.vue`, `frontend/src/components/OrgTree.vue`

- [ ] 集团/公司/部门管理页面（表格+弹窗+树形展示）
- [ ] 部门页面：左侧部门树→点击节点→右侧用户列表（含添加/移除用户、设置部门管理员）
- [ ] OrgTree 组件：可复用el-tree，支持懒加载
- [ ] 布局头部部门切换下拉：调用 my-departments API → 切换后刷新权限和菜单

**Stage 3 验证：** 创建集团→公司→部门树→用户多部门关联→部门管理员权限范围 ✓

---

## Stage 4: 数据字典 & 系统配置 (5 tasks)

### T4.1: DictType + DictEntry 模型 + 种子数据

**Files:** `backend/apps/dictionary/__init__.py`, `apps.py`, `models.py`

```python
class DictType(models.Model):
    code = models.CharField('类型编码', max_length=64, unique=True)
    name = models.CharField('类型名称', max_length=128)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    class Meta: db_table = 'sys_dict_type'; verbose_name = '字典类型'

class DictEntry(models.Model):
    dict_type = models.ForeignKey(DictType, on_delete=models.CASCADE, related_name='entries')
    code = models.CharField('编码', max_length=64)
    label = models.CharField('标签', max_length=128)
    sort = models.IntegerField('排序', default=0)
    status = models.BooleanField('启用', default=True)
    css_class = models.CharField('CSS样式', max_length=64, blank=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    class Meta: db_table = 'sys_dict_entry'; verbose_name = '字典条目'; unique_together=[('dict_type','code')]; ordering=['sort']
```

- [ ] `python manage.py makemigrations dictionary && python manage.py migrate`
- [ ] 种子数据migration：SEX(0未知/1男/2女), STATUS(0停用/1启用), PWD_LEVEL(1低/2中/3高), PAGE_SIZE(10/20/50/100), TRAIN_STATUS(已培训/未培训/待复训)

### T4.2: Dict CRUD Views

**Files:** `backend/apps/dictionary/views.py`, `serializers.py`, `urls.py`

- [ ] DictTypeViewSet：标准CRUD
- [ ] DictEntryViewSet：按dict_type过滤
- [ ] `GET /api/dict/entries/?type=SEX`：前端下拉组件使用的公开接口（AllowAny或使用登录态均可）

### T4.3: SysConfig 模型 + 种子数据

**Files:** `backend/apps/system/__init__.py`, `apps.py`, `models.py`

```python
class SysConfig(models.Model):
    TYPE_CHOICES = [('string','字符串'),('integer','整数'),('boolean','布尔'),('select','下拉'),('upload','上传')]
    code = models.CharField('配置编码', max_length=64, unique=True)
    name = models.CharField('配置名称', max_length=128)
    value = models.TextField('配置值')
    type = models.CharField('类型', max_length=16, choices=TYPE_CHOICES, default='string')
    dict_type_code = models.CharField('关联字典', max_length=64, blank=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: db_table = 'sys_config'; verbose_name = '系统配置'

    @classmethod
    def get_value(cls, code, default=None):
        config = cls.objects.filter(code=code, status=True).first()
        return config.value if config else default
```

- [ ] `python manage.py makemigrations system && python manage.py migrate`
- [ ] 种子数据：sys.name(企业管理系统), sys.page_size(20), sys.pwd_level(2), sys.login_retry(5), sys.lock_minutes(15), sys.session_max(3), sys.captcha_after(3), sys.data_scope(false)

### T4.4: SysConfig CRUD Views + 公开配置 API

- [ ] SysConfigViewSet：标准CRUD，安全类配置修改记录审计日志
- [ ] `GET /api/public/config/`(AllowAny)：返回前端公开配置（名称/logo/验证码触发次数等），用于登录页
- [ ] 配置变更时同步写入 Redis 缓存

### T4.5: 前端字典组件 + 管理页面

**Files:** `frontend/src/components/DictSelect.vue`, `DictTag.vue`, `frontend/src/views/dict/type.vue|entry.vue`, `frontend/src/views/config/index.vue`

- [ ] DictSelect：`<dict-select dict-type="SEX" v-model="value" />` — 自动从 appStore.dictCache 或 API 获取条目，渲染 el-select
- [ ] DictTag：`<dict-tag dict-type="STATUS" :value="1" />` — 渲染 el-tag，支持 css_class 指定颜色
- [ ] 字典类型管理页 + 字典条目管理页
- [ ] 系统配置管理页：表格+编辑弹窗，select类型联动字典下拉

**Stage 4 验证：** 字典CRUD→Select/Tag组件正确渲染→系统配置修改生效→公开配置API正常 ✓

---

## Stage 5: 用户个人中心 (4 tasks)

### T5.1: 用户中心 Views

**Files:** `backend/apps/usercenter/__init__.py`, `apps.py`, `views.py`, `serializers.py`, `urls.py`

- [ ] `GET/PUT /api/usercenter/profile/`：查看/编辑基本信息（头像支持上传）
- [ ] `PUT /api/usercenter/password/`：`{old_password, new_password}` → 校验旧密码正确性 + 新密码复杂度(从sys.pwd_level读取级别)
- [ ] `PUT /api/usercenter/bind-phone/`：`{phone, code}` → 验证码校验 → 更新
- [ ] `PUT /api/usercenter/bind-email/`：`{email, code}` → 验证码校验 → 更新
- [ ] `GET /api/usercenter/security-overview/`：返回手机/邮箱绑定状态、密码强度等级

### T5.2: 设备管理 + 登录历史 Views

- [ ] `GET /api/usercenter/devices/`：当前用户活跃设备列表
- [ ] `DELETE /api/usercenter/devices/{device_id}/`：强制下线（调用TokenService.revoke_device）
- [ ] `GET /api/usercenter/login-history/`：分页返回登录日志

### T5.3: 前端用户中心页面

**Files:** `frontend/src/api/usercenter.js`, `frontend/src/views/usercenter/index.vue`

- [ ] `api/usercenter.js`：getProfile, updateProfile, changePassword, bindPhone, bindEmail, getDevices, kickDevice, getLoginHistory, getSecurityOverview
- [ ] `views/usercenter/index.vue`：
  - 左侧导航：基本信息/安全设置/在线设备/登录历史/安全概览
  - 基本信息：头像上传裁剪(vue-cropper或el-upload+裁剪)+表单
  - 安全设置：修改密码+手机绑定+邮箱绑定
  - 在线设备：表格+下线按钮（当前设备高亮标识）
  - 登录历史：分页表格
  - 安全概览：卡片+评分（绑定项/密码强度）

### T5.4: 整体联调与收尾

- [ ] 所有 Django Admin 注册 Model
- [ ] 前端路由按模块整理完整
- [ ] 系统配置通过 `/api/public/config/` 在登录页加载
- [ ] 前后端联调所有接口，确保响应格式一致

---

## Full System Verification

- [ ] 登录流程：验证码触发→密码复杂度→锁定机制→多设备踢下线
- [ ] RBAC：角色→权限→菜单→用户绑定→菜单/按钮正确显示/隐藏
- [ ] 组织架构：集团→公司→部门树→用户多部门→部门切换→部门管理员
- [ ] 数据字典：类型/条目管理→系统配置关联字典→DictSelect/DictTag
- [ ] 系统配置：修改名称/logo→登录页展示变化→安全策略生效
- [ ] 用户中心：头像/密码/手机/邮箱→设备管理→登录历史
- [ ] API 格式：所有接口 `{code, data, message}` 一致
- [ ] 鉴权：未登录→40100，无权限→40300
- [ ] 日志：请求日志正常，审计日志记录关键操作
""")

# Write all sections
with open(PLAN, 'w', encoding='utf-8') as f:
    for section in SECTIONS:
        f.write(section)

import os
size = os.path.getsize(PLAN)
print(f'Plan written: {size} bytes')
