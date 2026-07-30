from django.db import models


class DictType(models.Model):
    code = models.CharField('类型编码', max_length=64, unique=True)
    name = models.CharField('类型名称', max_length=128)
    status = models.BooleanField('启用', default=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_dict_type'
        verbose_name = '字典类型'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.name} ({self.code})'


class DictEntry(models.Model):
    dict_type = models.ForeignKey(DictType, on_delete=models.CASCADE, related_name='entries')
    code = models.CharField('编码', max_length=64)
    label = models.CharField('标签', max_length=128)
    sort = models.IntegerField('排序', default=0)
    status = models.BooleanField('启用', default=True)
    css_class = models.CharField('CSS样式', max_length=64, blank=True)
    remark = models.CharField('备注', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_dict_entry'
        verbose_name = '字典条目'
        verbose_name_plural = verbose_name
        unique_together = [('dict_type', 'code')]
        ordering = ['sort']

    def __str__(self):
        return f'{self.label} ({self.code})'
