from django.contrib.auth.models import AbstractUser
from django.db import models


class UserProfile(AbstractUser):
    nickname = models.CharField('昵称', max_length=64, blank=True)
    phone = models.CharField('手机号', max_length=11, blank=True, unique=True, null=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True)
    employee_no = models.CharField('工号', max_length=32, blank=True)
    position = models.CharField('职位', max_length=64, blank=True)
    birthday = models.DateField('生日', null=True, blank=True)
    gender = models.CharField('性别', max_length=1, choices=[('0', '未知'), ('1', '男'), ('2', '女')], default='0')
    status = models.BooleanField('启用', default=True)
    roles = models.ManyToManyField('rbac.Role', blank=True, related_name='users', verbose_name='角色')
    direct_permissions = models.ManyToManyField('rbac.Permission', blank=True, related_name='direct_users', verbose_name='直接权限')

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name


class Device(models.Model):
    """登录设备管理"""
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='devices')
    device_id = models.CharField('设备ID', max_length=64, unique=True)
    refresh_token = models.TextField('RefreshToken', blank=True)
    ip = models.GenericIPAddressField('登录IP', blank=True, null=True)
    user_agent = models.TextField('UserAgent', blank=True)
    login_time = models.DateTimeField('登录时间', auto_now_add=True)
    is_active = models.BooleanField('活跃', default=True)

    class Meta:
        db_table = 'sys_device'
        verbose_name = '登录设备'
        ordering = ['-login_time']


class LoginLog(models.Model):
    """登录审计日志"""
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='login_logs', null=True)
    username = models.CharField('用户名', max_length=150)
    ip = models.GenericIPAddressField('IP', blank=True, null=True)
    user_agent = models.TextField('UA', blank=True)
    login_time = models.DateTimeField('登录时间', auto_now_add=True)
    result = models.CharField('结果', max_length=32)  # success / fail / locked / kicked
    fail_reason = models.CharField('失败原因', max_length=255, blank=True)

    class Meta:
        db_table = 'sys_login_log'
        verbose_name = '登录日志'
