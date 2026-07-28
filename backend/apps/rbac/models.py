from django.db import models


class Permission(models.Model):
    code = models.CharField('权限编码', max_length=128, unique=True, help_text='格式: 模块:操作:资源, 如 sys:user:create')
    name = models.CharField('权限名称', max_length=128)
    module = models.CharField('所属模块', max_length=64, blank=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_permission'
        verbose_name = '权限'
        ordering = ['code']

    def __str__(self):
        return f'{self.name}({self.code})'


class Role(models.Model):
    name = models.CharField('角色名称', max_length=64, unique=True)
    code = models.CharField('角色编码', max_length=64, unique=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    permissions = models.ManyToManyField(Permission, blank=True, related_name='roles', verbose_name='权限列表')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_role'
        verbose_name = '角色'

    def __str__(self):
        return self.name


class Menu(models.Model):
    TYPE_CHOICES = [('directory', '目录'), ('menu', '菜单'), ('button', '按钮')]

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

    class Meta:
        db_table = 'sys_menu'
        verbose_name = '菜单'
        ordering = ['sort']

    def __str__(self):
        return self.name
