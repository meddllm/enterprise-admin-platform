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

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
