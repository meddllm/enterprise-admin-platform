from django.contrib.auth.models import AbstractUser
from django.db import models

class UserProfile(AbstractUser):
    """用户基础信息"""
    phone = models.CharField('手机号', max_length=20, unique=True, null=True, blank=True)
    avatar = models.URLField('头像', max_length=500, blank=True, default='')
    is_active_in_org = models.BooleanField('组织内活跃', default=True)

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
        db_table = 'sys_user'

    def __str__(self):
        return self.username
