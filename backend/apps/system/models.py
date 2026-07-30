from django.db import models
from django.core.cache import cache


class SysConfig(models.Model):
    TYPE_CHOICES = [
        ('string', '字符串'),
        ('integer', '整数'),
        ('boolean', '布尔'),
        ('select', '下拉'),
        ('upload', '上传'),
    ]

    code = models.CharField('配置编码', max_length=64, unique=True)
    name = models.CharField('配置名称', max_length=128)
    value = models.TextField('配置值')
    type = models.CharField('类型', max_length=16, choices=TYPE_CHOICES, default='string')
    dict_type_code = models.CharField('关联字典', max_length=64, blank=True)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sys_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.name} ({self.code})'

    @classmethod
    def get_value(cls, code, default=None):
        cached = cache.get(code)
        if cached is not None:
            return cached
        cached = cache.get(f'sysconfig:{code}')
        if cached is not None:
            cache.set(code, cached, timeout=None)
            return cached
        config = cls.objects.filter(code=code, status=True).first()
        if not config:
            return default
        cache.set(code, config.value, timeout=None)
        cache.set(f'sysconfig:{code}', config.value, timeout=None)
        return config.value
