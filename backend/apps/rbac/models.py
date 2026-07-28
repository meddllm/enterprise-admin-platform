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
