from django.db import models

class Group(models.Model):
    name = models.CharField('名称', max_length=128)
    code = models.CharField('编码', max_length=64, unique=True)
    short_name = models.CharField('简称', max_length=64, blank=True)
    sort = models.IntegerField('排序', default=0)
    status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_group'
        verbose_name = '集团'


class Company(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='companies')
    name = models.CharField('名称', max_length=128)
    code = models.CharField('编码', max_length=64, unique=True)
    short_name = models.CharField('简称', max_length=64, blank=True)
    sort = models.IntegerField('排序', default=0)
    status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_company'
        verbose_name = '公司'
        verbose_name_plural = '公司'


class Department(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='departments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    name = models.CharField('名称', max_length=128)
    code = models.CharField('编码', max_length=64, unique=True)
    sort = models.IntegerField('排序', default=0)
    status = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_department'
        verbose_name = '部门'
