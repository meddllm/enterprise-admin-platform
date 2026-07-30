"""种子数据：权限 + 菜单 + 管理员角色"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
import django
django.setup()

from apps.rbac.models import Permission, Menu, Role
from apps.account.models import UserProfile
from apps.org.models import Group, Company, Department, UserDepartment, DepartmentAdmin
from apps.dictionary.models import DictType, DictEntry
from apps.system.models import SysConfig

# ── 权限 ──
perms = [
    ('sys:dashboard', '仪表盘', '系统'),
    # 用户管理
    ('sys:user:list', '用户列表', '用户管理'),
    ('sys:user:create', '新增用户', '用户管理'),
    ('sys:user:edit', '编辑用户', '用户管理'),
    ('sys:user:delete', '删除用户', '用户管理'),
    # 角色管理
    ('sys:role:list', '角色列表', '角色管理'),
    ('sys:role:create', '新增角色', '角色管理'),
    ('sys:role:edit', '编辑角色', '角色管理'),
    ('sys:role:delete', '删除角色', '角色管理'),
    ('sys:role:assign', '分配权限', '角色管理'),
    # 菜单管理
    ('sys:menu:list', '菜单列表', '菜单管理'),
    ('sys:menu:create', '新增菜单', '菜单管理'),
    ('sys:menu:edit', '编辑菜单', '菜单管理'),
    ('sys:menu:delete', '删除菜单', '菜单管理'),
    # 组织架构
    ('sys:group:list', '集团列表', '组织架构'),
    ('sys:group:create', '新增集团', '组织架构'),
    ('sys:group:edit', '编辑集团', '组织架构'),
    ('sys:group:delete', '删除集团', '组织架构'),
    ('sys:company:list', '公司列表', '组织架构'),
    ('sys:company:create', '新增公司', '组织架构'),
    ('sys:company:edit', '编辑公司', '组织架构'),
    ('sys:company:delete', '删除公司', '组织架构'),
    ('sys:dept:list', '部门列表', '组织架构'),
    ('sys:dept:create', '新增部门', '组织架构'),
    ('sys:dept:edit', '编辑部门', '组织架构'),
    ('sys:dept:delete', '删除部门', '组织架构'),
    # 字典管理
    ('sys:dict:list', '字典列表', '字典管理'),
    ('sys:dict:create', '新增字典', '字典管理'),
    ('sys:dict:edit', '编辑字典', '字典管理'),
    ('sys:dict:delete', '删除字典', '字典管理'),
    # 系统配置
    ('sys:config:list', '配置列表', '系统配置'),
    ('sys:config:edit', '编辑配置', '系统配置'),
]

objs = {}
for code, name, module in perms:
    obj, created = Permission.objects.get_or_create(code=code, defaults={'name': name, 'module': module, 'status': True})
    objs[code] = obj
print(f'Permissions: {Permission.objects.count()} created')

# ── 菜单 ──
# 系统管理 (目录)
sys_mgmt, _ = Menu.objects.get_or_create(
    name='系统管理', type='directory', path='/system', icon='Setting', sort=1, defaults={'status': True, 'permission_code': ''}
)

user_menu, _ = Menu.objects.get_or_create(
    name='用户管理', type='menu', parent=sys_mgmt, path='/system/users', component='system/user/index.vue', sort=1,
    defaults={'status': True, 'permission_code': 'sys:user:list', 'icon': 'User'}
)
role_menu, _ = Menu.objects.get_or_create(
    name='角色管理', type='menu', parent=sys_mgmt, path='/system/roles', component='system/role/index.vue', sort=2,
    defaults={'status': True, 'permission_code': 'sys:role:list', 'icon': 'Avatar'}
)
menu_menu, _ = Menu.objects.get_or_create(
    name='菜单管理', type='menu', parent=sys_mgmt, path='/system/menus', component='system/menu/index.vue', sort=3,
    defaults={'status': True, 'permission_code': 'sys:menu:list', 'icon': 'Menu'}
)

# 组织架构 (目录)
org_mgmt, _ = Menu.objects.get_or_create(
    name='组织架构', type='directory', path='/org', icon='OfficeBuilding', sort=2, defaults={'status': True, 'permission_code': ''}
)
Menu.objects.get_or_create(
    name='集团管理', type='menu', parent=org_mgmt, path='/org/groups', component='org/group.vue', sort=1,
    defaults={'status': True, 'permission_code': 'sys:group:list', 'icon': 'Grid'}
)
Menu.objects.get_or_create(
    name='公司管理', type='menu', parent=org_mgmt, path='/org/companies', component='org/company.vue', sort=2,
    defaults={'status': True, 'permission_code': 'sys:company:list', 'icon': 'Office'}
)
Menu.objects.get_or_create(
    name='部门管理', type='menu', parent=org_mgmt, path='/org/departments', component='org/department.vue', sort=3,
    defaults={'status': True, 'permission_code': 'sys:dept:list', 'icon': 'School'}
)

# 字典管理 (目录)
dict_mgmt, _ = Menu.objects.get_or_create(
    name='字典管理', type='directory', path='/dict', icon='Collection', sort=3, defaults={'status': True, 'permission_code': ''}
)
Menu.objects.get_or_create(
    name='字典类型', type='menu', parent=dict_mgmt, path='/dict/types', component='dict/type.vue', sort=1,
    defaults={'status': True, 'permission_code': 'sys:dict:list', 'icon': 'Tickets'}
)
Menu.objects.get_or_create(
    name='字典条目', type='menu', parent=dict_mgmt, path='/dict/entries', component='dict/entry.vue', sort=2,
    defaults={'status': True, 'permission_code': 'sys:dict:list', 'icon': 'List'}
)

# 系统配置
config_mgmt, _ = Menu.objects.get_or_create(
    name='系统配置', type='directory', path='/config', icon='Tools', sort=4, defaults={'status': True, 'permission_code': ''}
)
Menu.objects.get_or_create(
    name='系统配置', type='menu', parent=config_mgmt, path='/config/list', component='config/index.vue', sort=1,
    defaults={'status': True, 'permission_code': 'sys:config:list', 'icon': 'SetUp'}
)
print(f'Menus: {Menu.objects.count()} created')

# ── 管理员角色 ──
admin_role, _ = Role.objects.get_or_create(
    code='admin', defaults={'name': '超级管理员', 'status': True, 'remark': '拥有所有权限'}
)
admin_role.permissions.set(Permission.objects.filter(status=True))
print(f'Role "admin" has {admin_role.permissions.count()} permissions')

# ── 给 admin 用户分配角色 ──
admin_user, _ = UserProfile.objects.get_or_create(
    username='admin',
    defaults={'nickname': '系统管理员', 'status': True, 'is_active': True},
)
if not admin_user.has_usable_password():
    admin_user.set_password('admin123')
    admin_user.save()
admin_user.roles.add(admin_role)
print(f'User "admin" assigned role "admin"')

print('\nSeed data complete!')
print('  Login: admin / admin123')
print('  Login URL: http://localhost:8000/login')

# ---------------------------------------------------------------------------
# Realistic enterprise demo data. All records are upserted so this script is
# safe to run after every migration during local development.
# ---------------------------------------------------------------------------

def ensure_user(username, password, nickname, email, position, status=True):
    user, created = UserProfile.objects.get_or_create(
        username=username,
        defaults={
            'nickname': nickname,
            'email': email,
            'position': position,
            'status': status,
            'is_active': status,
        },
    )
    changed = False
    for field, value in {
        'nickname': nickname,
        'email': email,
        'position': position,
        'status': status,
        'is_active': status,
    }.items():
        if getattr(user, field) != value:
            setattr(user, field, value)
            changed = True
    if created or not user.has_usable_password():
        user.set_password(password)
        changed = True
    if changed:
        user.save()
    return user


enterprise_group, _ = Group.objects.update_or_create(
    code='NOVA',
    defaults={
        'name': '星河科技集团',
        'short_name': '星河科技',
        'sort': 1,
        'status': True,
    },
)

company, _ = Company.objects.update_or_create(
    code='NOVA-HQ',
    defaults={
        'group': enterprise_group,
        'name': '星河科技有限公司',
        'short_name': '星河科技',
        'sort': 1,
        'status': True,
    },
)

department_specs = [
    ('NOVA-CEO', '总经办', None, 1),
    ('NOVA-HR', '人力资源部', None, 2),
    ('NOVA-FIN', '财务部', None, 3),
    ('NOVA-SALES', '市场销售部', None, 4),
    ('NOVA-TECH', '技术研发中心', None, 5),
    ('NOVA-OPS', '运营交付中心', None, 6),
]
departments = {}
for code, name, parent_code, sort in department_specs:
    department, _ = Department.objects.update_or_create(
        code=code,
        defaults={
            'company': company,
            'parent': departments.get(parent_code),
            'name': name,
            'sort': sort,
            'status': True,
        },
    )
    departments[code] = department

sub_department_specs = [
    ('NOVA-TECH-FE', '前端工程组', 'NOVA-TECH', 1),
    ('NOVA-TECH-BE', '后端工程组', 'NOVA-TECH', 2),
    ('NOVA-TECH-QA', '质量保障组', 'NOVA-TECH', 3),
    ('NOVA-SALES-KEY', '大客户部', 'NOVA-SALES', 1),
    ('NOVA-SALES-CHANNEL', '渠道部', 'NOVA-SALES', 2),
]
for code, name, parent_code, sort in sub_department_specs:
    department, _ = Department.objects.update_or_create(
        code=code,
        defaults={
            'company': company,
            'parent': departments[parent_code],
            'name': name,
            'sort': sort,
            'status': True,
        },
    )
    departments[code] = department

demo_users = {
    'admin': ensure_user('admin', 'admin123', '系统管理员', 'admin@novatech.example', '系统管理员'),
    'hr_manager': ensure_user('hr_manager', 'Hr@123456', '林晓雯', 'hr@novatech.example', '人力资源总监'),
    'tech_manager': ensure_user('tech_manager', 'Tech@123456', '周启明', 'tech@novatech.example', '技术研发中心负责人'),
    'sales_manager': ensure_user('sales_manager', 'Sales@123456', '陈思远', 'sales@novatech.example', '市场销售部负责人'),
    'employee': ensure_user('employee', 'User@123456', '王小雨', 'employee@novatech.example', '后端工程师'),
}

role_specs = [
    ('hr', '人力资源专员', '负责员工与组织资料维护'),
    ('department_manager', '部门负责人', '负责本部门业务与人员管理'),
    ('employee', '普通员工', '访问个人中心和企业基础信息'),
]
role_map = {}
for code, name, remark in role_specs:
    role_map[code], _ = Role.objects.update_or_create(
        code=code,
        defaults={'name': name, 'remark': remark, 'status': True},
    )

role_map['hr'].permissions.set(Permission.objects.filter(
    code__in=[
        'sys:user:list', 'sys:user:create', 'sys:user:edit',
        'sys:group:list', 'sys:company:list', 'sys:dept:list',
        'sys:dept:create', 'sys:dept:edit', 'sys:dict:list',
    ],
    status=True,
))
role_map['department_manager'].permissions.set(Permission.objects.filter(
    code__in=['sys:user:list', 'sys:user:edit', 'sys:dept:list'],
    status=True,
))
role_map['employee'].permissions.set(Permission.objects.filter(
    code__in=['sys:dashboard'],
    status=True,
))

department_assignments = [
    ('hr_manager', 'NOVA-HR', True, 'hr'),
    ('tech_manager', 'NOVA-TECH', True, 'department_manager'),
    ('sales_manager', 'NOVA-SALES', True, 'department_manager'),
    ('employee', 'NOVA-TECH-BE', True, 'employee'),
]
for username, department_code, is_primary, role_code in department_assignments:
    user = demo_users[username]
    department = departments[department_code]
    UserDepartment.objects.update_or_create(
        user=user,
        department=department,
        defaults={'is_primary': is_primary, 'status': 'active'},
    )
    user.roles.add(role_map[role_code])

DepartmentAdmin.objects.update_or_create(
    user=demo_users['hr_manager'],
    department=departments['NOVA-HR'],
)
DepartmentAdmin.objects.update_or_create(
    user=demo_users['tech_manager'],
    department=departments['NOVA-TECH'],
)
DepartmentAdmin.objects.update_or_create(
    user=demo_users['sales_manager'],
    department=departments['NOVA-SALES'],
)

dict_specs = {
    'EMPLOYEE_STATUS': ('员工状态', [
        ('active', '在职', 'success'),
        ('probation', '试用期', 'warning'),
        ('leave', '离职', 'info'),
    ]),
    'EMPLOYEE_TYPE': ('员工类型', [
        ('regular', '正式员工', 'success'),
        ('intern', '实习生', 'warning'),
        ('outsourced', '外包人员', 'info'),
    ]),
    'NOTICE_LEVEL': ('通知级别', [
        ('normal', '普通', 'info'),
        ('important', '重要', 'warning'),
        ('urgent', '紧急', 'danger'),
    ]),
}
for type_code, (type_name, entries) in dict_specs.items():
    dict_type, _ = DictType.objects.update_or_create(
        code=type_code,
        defaults={'name': type_name, 'status': True},
    )
    for sort, (entry_code, label, css_class) in enumerate(entries, start=1):
        DictEntry.objects.update_or_create(
            dict_type=dict_type,
            code=entry_code,
            defaults={
                'label': label,
                'sort': sort,
                'status': True,
                'css_class': css_class,
            },
        )

config_specs = [
    ('sys.name', '系统名称', '锦程企业管控平台', 'string'),
    ('sys.page_size', '默认分页大小', '20', 'integer'),
    ('sys.pwd_level', '密码安全级别', '2', 'select'),
    ('sys.login_retry', '登录失败锁定次数', '5', 'integer'),
    ('sys.lock_minutes', '账号锁定时长（分钟）', '15', 'integer'),
    ('sys.session_max', '单用户最大在线设备数', '3', 'integer'),
    ('sys.captcha_after', '验证码触发失败次数', '3', 'integer'),
    ('sys.data_scope', '启用数据权限隔离', 'true', 'boolean'),
]
for code, name, value, config_type in config_specs:
    SysConfig.objects.update_or_create(
        code=code,
        defaults={
            'name': name,
            'value': value,
            'type': config_type,
            'status': True,
        },
    )

print('Enterprise demo data ready: 锦程企业管控平台')
print('  admin / admin123')
print('  hr_manager / Hr@123456')
print('  tech_manager / Tech@123456')
print('  sales_manager / Sales@123456')
print('  employee / User@123456')
