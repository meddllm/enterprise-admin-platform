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


class UserDepartment(models.Model):
    user = models.ForeignKey('account.UserProfile', on_delete=models.CASCADE, related_name='user_departments')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='user_departments')
    is_primary = models.BooleanField('主部门', default=False)
    status = models.CharField('状态', max_length=16, choices=[('active', '在职'), ('leave', '离职'), ('suspended', '挂起')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_user_department'
        unique_together = [('user', 'department')]
        verbose_name = '用户部门关联'


class DepartmentAdmin(models.Model):
    user = models.ForeignKey('account.UserProfile', on_delete=models.CASCADE, related_name='managed_departments')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='admins')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_department_admin'
        unique_together = [('user', 'department')]
        verbose_name = '部门管理员'
