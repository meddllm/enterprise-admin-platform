# 企业级后台管理系统 - 设计方案

> 日期: 2026-07-28
> 状态: 待实施
> 技术栈: Django 4.x + Vue 3 + Element Plus + MySQL 8.0

---

## 一、项目概述

构建一套企业级后台管理系统，涵盖身份认证、RBAC 权限、组织架构、数据字典、系统配置、用户中心等核心能力。系统为单租户模式，支持集团→公司→部门→用户四级组织架构。

**部署模式：** Django 模板直接 serve Vue 编译后的静态资源，统一部署，不分离。

---

## 二、统一前后端交互规范

### 2.1 API 响应格式（强制约定）

**成功响应：**
```json
{
  "code": 200,
  "data": { ... },
  "message": "操作成功"
}
```

**列表分页响应：**
```json
{
  "code": 200,
  "data": {
    "items": [...],
    "total": 100,
    "page": 1,
    "page_size": 20
  },
  "message": "查询成功"
}
```

**错误响应：**
```json
{
  "code": 40001,
  "data": null,
  "message": "用户名或密码错误"
}
```

### 2.2 统一错误码体系

| 码段 | 含义 | 示例 |
|------|------|------|
| 200 | 成功 | 操作成功 |
| 40000-40099 | 参数校验错误 | 40001: 必填字段缺失, 40002: 数据格式错误 |
| 40100-40199 | 认证相关 | 40100: 未登录, 40101: Token过期, 40102: 异地登录被踢 |
| 40300-40399 | 权限相关 | 40300: 无操作权限, 40301: 数据越权访问 |
| 40400-40499 | 资源不存在 | 40400: 资源未找到 |
| 50000-50099 | 服务器内部错误 | 50000: 系统内部错误 |

### 2.3 前端统一封装

- **Axios 请求拦截器**：自动携带 JWT Token (Authorization: Bearer xxx)，自动拼接 `/api/` 前缀
- **Axios 响应拦截器**：自动解包 `data` 字段，统一错误提示（Element Plus Message），Token 过期自动刷新
- **Pinia 核心 Store**：
  - `userStore` — 用户信息、登录状态、部门上下文
  - `appStore` — 系统配置、字典缓存
  - `permissionStore` — 有效权限列表、菜单树

---

## 三、阶段 0：基础框架

### 3.1 全局异常捕获

- Django Middleware 捕获所有未处理异常
- 统一包装为 `{code: 50000, data: null, message: "系统内部错误"}`
- `DEBUG=True` 时返回完整 traceback；`DEBUG=False` 时仅返回错误码和通用提示

### 3.2 日志埋点

- Python `logging` 模块，自定义 RequestLogMiddleware
- 记录字段：请求路径、耗时(ms)、用户ID、IP、User-Agent、请求参数（密码等敏感字段脱敏）
- 日志按天分割（TimedRotatingFileHandler），保留 90 天
- 关键操作（登录、权限变更、配置修改、用户增删）单独写入审计日志表

### 3.3 接口鉴权拦截

- `AuthMiddleware`：验证 JWT Access Token，白名单路径（登录、验证码、公开配置API）跳过
- `PermissionMiddleware`：查用户有效权限集合，校验请求所需权限（阶段2完善）
- 鉴权失败返回 `{code: 40100, message: "请先登录"}`

---

## 四、阶段 1：统一身份会话管理

### 4.1 JWT 双令牌机制

| 令牌 | 存储 | 有效期 | 用途 |
|------|------|--------|------|
| Access Token | 前端内存 (Pinia) | 30分钟 | 携带用户ID、用户名、当前设备ID |
| Refresh Token | 数据库 + 前端 localStorage | 7天 | 无感刷新 Access Token |

**续期流程：**
```
Access Token 过期 (40101)
  → 前端拦截器自动用 Refresh Token 调用 /api/auth/refresh
  → 成功：刷新 Access Token，重放原始请求
  → 失败 (Refresh Token 也过期/被踢)：跳转登录页
```

### 4.2 多设备管理与异地登录踢下线

- 每次登录生成唯一设备 ID（UUID），关联 IP、User-Agent、登录时间
- 设备表：`user_id, device_id, refresh_token, ip, user_agent, login_time, is_active`
- 最多允许 N 个设备同时在线（默认 3 个，系统配置可控）
- 超出上限：**按最早登录时间踢下线**，标记其 Refresh Token 失效
- 被踢设备下次请求返回 `40102`（异地登录被踢）→ 前端提示并跳转

### 4.3 登录安全校验

**验证码：**
- 登录页集成图形验证码（自绘，存入 Redis，5分钟有效）
- 连续登录失败 ≥ 3 次后，强制显示验证码（次数由 `sys.captcha_after` 配置控制）

**密码复杂度：**（由 `sys.pwd_level` 系统配置控制）

| 级别 | 要求 |
|------|------|
| 1 - 低 | 密码长度 ≥ 6 位 |
| 2 - 中 | 密码长度 ≥ 8 位，包含数字 + 字母 |
| 3 - 高 | 密码长度 ≥ 10 位，包含大写 + 小写 + 数字 + 特殊字符 |

**登录失败锁定：**
- 连续失败 5 次 → 锁定账户 15 分钟
- 连续失败 10 次 → 锁定账户 2 小时
- 锁定期间正确密码也拒绝登录，返回剩余锁定时间
- 管理员可在后台手动解锁（清除失败计数）
- 失败计数存入 Redis，带 TTL，到期自动清零

### 4.4 登录审计日志

数据库表 `login_log`：`user_id, username, ip, device_info, login_time, result (success/fail/reason), fail_count`

---

## 五、阶段 2：RBAC 权限 + 菜单管理

### 5.1 数据模型

```
用户(User) N←→M 角色(Role) N←→M 权限(Permission)
  ↑                              ↑
  └─────── 直接赋权 N←→M ────────┘（保留扩展，默认仅通过角色）
```

### 5.2 权限编码规范

格式：`{模块}:{操作}:{资源}`

| 示例 | 含义 |
|------|------|
| `sys:user:list` | 用户列表页查看 |
| `sys:user:create` | 新增用户 |
| `sys:user:edit` | 编辑用户 |
| `sys:user:delete` | 删除用户 |
| `sys:user:export` | 导出用户 |
| `sys:user:reset-pwd` | 重置密码 |
| `sys:role:list` | 角色列表 |
| `sys:role:assign` | 分配角色 |
| `sys:menu:manage` | 管理菜单 |

### 5.3 权限校验流程

```
请求 → AuthMiddleware (JWT校验) → PermissionMiddleware (权限校验)
  → 查用户有效权限集合 (角色权限 ∪ 部门内授予权限 ∪ 直接权限)
  → 匹配请求所需权限编码
  → 有权限：放行 / 无权限：返回 {code: 40300}
```

### 5.4 前端按钮级控制

- 登录后拉取用户权限列表 → 存入 `permissionStore`
- 路由守卫 `beforeEach`：无页面权限时拦截跳转
- `v-permission` 指令：控制按钮/元素显隐
  ```html
  <el-button v-permission="'sys:user:delete'">删除</el-button>
  <el-button v-permission="['sys:user:edit', 'sys:user:delete']">批量操作</el-button>
  ```

### 5.5 菜单表结构

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| parent_id | int | 上级菜单ID，支持无限级 |
| name | varchar(64) | 菜单名称 |
| path | varchar(128) | 路由路径 `/sys/user/list` |
| component | varchar(128) | Vue 组件路径 |
| icon | varchar(64) | Element Plus 图标 |
| sort | int | 排序号 |
| type | enum | directory(目录) / menu(菜单) / button(按钮) |
| permission_code | varchar(128) | 关联权限编码 |
| visible | bool | 是否显示（隐藏菜单但保留权限） |
| keep_alive | bool | 页面缓存 |

### 5.6 菜单-角色分配交互

- 左侧菜单树（支持多选勾选、半选状态）
- 勾选菜单节点 → 自动绑定该节点及下级所有 `permission_code`
- 可为角色分配菜单访问权限

---

## 六、阶段 3：组织架构

### 6.1 数据模型

```
集团(Group) 1→N 公司(Company) 1→N 部门(Department)
                                              ↓ N:M
                                            用户(User)
```

**集团 (group)：**
```
name, code, short_name, sort, status, created_at
```

**公司 (company)：**
```
name, code, short_name, group_id(FK), sort, status, created_at
```

**部门 (department)：**
```
name, code, company_id(FK), parent_id(FK→self, 允许树形), sort, status, created_at
```

**用户-部门关联 (user_department)：**
```
user_id(FK), department_id(FK), is_primary(是否主部门), status(在职/离职/挂起), created_at, updated_at
```

### 6.2 部门管理员

**部门管理员表 (department_admin)：**
```
user_id(FK), department_id(FK), created_at
```

**管理范围：**
- 管理本部门及所有下级部门的用户
- 为本部门范围内的用户分配角色/权限
- 查看本部门及下级部门的数据
- 管理部门结构（创建/修改/停用子部门）

**权限边界：** 不可越权管理上级部门和平级部门，不可修改其他部门管理员的权限范围。

### 6.3 部门上下文切换

- 用户右上角下拉选择当前工作的部门
- 切换后：菜单、权限、数据范围随之变化
- 默认上下文为 `is_primary=true` 的部门

### 6.4 数据权限（预留）

- 用户默认只能看到自己所在部门及下级部门的数据
- 系统配置 `sys.data_scope` 控制是否开启数据权限隔离

---

## 七、阶段 4：数据字典 & 系统配置

### 7.1 数据字典

**字典类型 (dict_type)：**
```
code, name, status, remark
```

**字典条目 (dict_entry)：**
```
dict_type_id(FK), code, label, sort, status, css_class(可选), remark
```

**示例数据：**
```
SEX     → 0:未知, 1:男, 2:女
STATUS  → 0:停用, 1:启用
PWD_LEVEL → 1:低(≥6位), 2:中(数字+字母≥8位), 3:高(大小写+数字+特殊≥10位)
PAGE_SIZE → 10, 20, 50, 100
TRAIN_STATUS → 1:已培训, 2:未培训, 3:待复训
```

**前端组件：**
- `<dict-select dict-type="SEX" />` → 自动渲染下拉选项
- `<dict-tag dict-type="STATUS" :value="1" />` → 渲染标签（支持 css_class 控制颜色）
- 字典数据前端 Pinia 缓存，首次加载后复用

### 7.2 系统配置

**配置表 (sys_config)：**
```
code          → 配置编码（如 sys.name）
name          → 配置名称（系统名称）
value         → 配置值
type          → string | integer | boolean | select | upload
dict_type_code → 当 type=select 时关联 dict_type.code，控制可选值
status        → 启用/停用
remark        → 备注
```

**预设配置项：**

| 编码 | 名称 | 类型 | 默认值 | 关联字典 |
|------|------|------|--------|---------|
| sys.name | 系统名称 | string | "企业管理系统" | - |
| sys.logo | 系统Logo | upload | - | - |
| sys.page_size | 默认分页大小 | select | "20" | PAGE_SIZE |
| sys.pwd_level | 密码安全级别 | select | "2" | PWD_LEVEL |
| sys.login_retry | 登录失败锁定次数 | integer | "5" | - |
| sys.lock_minutes | 锁定时间(分钟) | integer | "15" | - |
| sys.session_max | 最大同时在线设备数 | integer | "3" | - |
| sys.captcha_after | 验证码触发失败次数 | integer | "3" | - |
| sys.data_scope | 数据权限隔离开关 | boolean | "false" | - |

**安全规则：**
- 安全类配置修改后需二次确认弹窗
- 所有配置变更记录审计日志

---

## 八、阶段 5：用户个人中心

### 8.1 功能清单

| 模块 | 功能 | 说明 |
|------|------|------|
| 基本信息 | 查看/编辑 | 头像(上传裁剪)、昵称、手机号、邮箱、性别、生日 |
| 基本信息 | 只读 | 工号、所属部门(多个)、主部门、职位、入职日期 |
| 安全设置 | 修改密码 | 旧密码 → 新密码(校验复杂度) → 确认 |
| 安全设置 | 绑定手机 | 发送验证码 → 验证绑定 |
| 安全设置 | 绑定邮箱 | 发送验证邮件 → 验证绑定 |
| 在线设备 | 设备列表 | 设备名/IP/登录时间/当前设备标识 |
| 在线设备 | 强制下线 | 手动踢掉某个设备 |
| 登录历史 | 日志列表 | 时间/IP/设备/登录结果/失败原因 |
| 安全概览 | 评分卡片 | 绑定状态、密码强度、安全建议 |

### 8.2 界面布局

个人中心采用左右布局，左侧为导航菜单，右侧为内容区：

```
┌─────────────┬──────────────────────────┐
│  个人中心    │                          │
│  📋 基本信息 │    当前 Tab 的内容区       │
│  🔒 安全设置 │                          │
│  📱 在线设备 │                          │
│  📜 登录历史 │                          │
│  🛡️ 安全概览 │                          │
└─────────────┴──────────────────────────┘
```

---

## 九、项目目录结构

```
project/
├── backend/                       # Django 项目
│   ├── manage.py
│   ├── config/                    # 项目配置
│   │   ├── settings/
│   │   │   ├── base.py            # 通用配置
│   │   │   ├── dev.py             # 开发环境
│   │   │   └── prod.py            # 生产环境
│   │   ├── urls.py                # 根路由
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── core/                  # 核心模块
│   │   │   ├── middleware/        # 全局中间件 (异常、日志、鉴权)
│   │   │   ├── response.py       # 统一响应封装
│   │   │   ├── exceptions.py     # 自定义异常
│   │   │   └── utils.py          # 公共工具
│   │   ├── account/               # 身份认证
│   │   │   ├── models.py         # UserProfile, Device, LoginLog
│   │   │   ├── views.py          # 登录/注册/刷新Token/验证码
│   │   │   ├── serializers.py
│   │   │   ├── services.py       # TokenService, SecurityService
│   │   │   └── urls.py
│   │   ├── rbac/                  # RBAC 权限
│   │   │   ├── models.py         # Role, Permission, Menu
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── services.py       # PermissionService, MenuService
│   │   │   └── urls.py
│   │   ├── org/                   # 组织架构
│   │   │   ├── models.py         # Group, Company, Department, UserDept, DeptAdmin
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── dict/                  # 数据字典
│   │   │   ├── models.py         # DictType, DictEntry
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── system/                # 系统配置
│   │   │   ├── models.py         # SysConfig
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   └── usercenter/           # 用户个人中心
│   │       ├── views.py
│   │       ├── serializers.py
│   │       └── urls.py
│   └── utils/
│       ├── jwt_util.py           # JWT 工具
│       ├── response.py           # 响应工具函数
│       └── validators.py         # 通用校验器
├── frontend/                      # Vue 3 项目
│   ├── src/
│   │   ├── api/                  # API 请求封装
│   │   │   ├── request.js        # Axios 封装 (拦截器)
│   │   │   ├── account.js        # 认证 API
│   │   │   ├── rbac.js           # 权限 API
│   │   │   ├── org.js            # 组织 API
│   │   │   ├── dict.js           # 字典 API
│   │   │   ├── system.js         # 系统配置 API
│   │   │   └── usercenter.js     # 个人中心 API
│   │   ├── components/           # 通用组件
│   │   │   ├── DictSelect.vue    # 字典下拉选择
│   │   │   ├── DictTag.vue       # 字典标签
│   │   │   ├── OrgTree.vue       # 组织树
│   │   │   ├── MenuTree.vue      # 菜单树 (带复选框)
│   │   │   └── UserAvatar.vue    # 头像上传裁剪
│   │   ├── directives/           # 自定义指令
│   │   │   └── permission.js     # v-permission 指令
│   │   ├── router/
│   │   │   └── index.js          # 路由 + 权限守卫
│   │   ├── store/
│   │   │   ├── user.js           # 用户/设备状态
│   │   │   ├── app.js            # 系统配置/字典缓存
│   │   │   └── permission.js     # 权限/菜单
│   │   ├── views/
│   │   │   ├── login/            # 登录页
│   │   │   ├── dashboard/        # 首页仪表盘
│   │   │   ├── system/           # 系统管理
│   │   │   │   ├── user/         # 用户管理
│   │   │   │   ├── role/         # 角色管理
│   │   │   │   └── menu/         # 菜单管理
│   │   │   ├── org/              # 组织架构
│   │   │   ├── dict/             # 数据字典
│   │   │   ├── config/           # 系统配置
│   │   │   └── usercenter/       # 个人中心
│   │   └── utils/
│   │       ├── auth.js           # Token 管理
│   │       └── constants.js      # 前端常量
│   ├── vite.config.js
│   └── package.json
├── docs/
│   └── superpowers/
│       └── specs/
│           └── 2026-07-28-enterprise-management-system-design.md
└── requirements.txt
```

---

## 十、技术选型明细

| 层级 | 技术 | 说明 |
|------|------|------|
| 后端框架 | Django 4.2 LTS | ORM、中间件、Admin、生态丰富 |
| API | Django REST Framework | 序列化、视图集、认证类 |
| 认证 | djangorestframework-simplejwt | JWT 认证 |
| 跨域 | django-cors-headers | CORS 配置 |
| 缓存 | django-redis | Redis 缓存，验证码/失败计数 |
| 数据库 | MySQL 8.0 | InnoDB, utf8mb4 |
| 前端框架 | Vue 3 Composition API | `<script setup>` |
| UI 组件库 | Element Plus | 企业级组件库 |
| 构建工具 | Vite | 快速开发体验 |
| 状态管理 | Pinia | Vue 3 官方推荐 |
| 路由 | Vue Router 4 | 路由守卫 |
| HTTP | Axios | 拦截器封装 |
| Python 依赖 | Pillow, django-filter, drf-spectacular | 图片处理、过滤、API文档 |

---

## 十一、实施顺序

按阶段依次实施，每个阶段完成后进行联调确认：

1. **阶段 0** — 基础框架（项目脚手架、统一响应、异常、日志、JWT中间件）
2. **阶段 1** — 身份会话（登录/注册/Token管理/验证码/安全策略）
3. **阶段 2** — RBAC 权限（角色/权限/菜单/按钮级控制）
4. **阶段 3** — 组织架构（集团→公司→部门→用户关联/部门管理员）
5. **阶段 4** — 数据字典 & 系统配置
6. **阶段 5** — 用户个人中心
