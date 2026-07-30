from django.contrib import admin
from .models import UserProfile, Device, LoginLog


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['username', 'nickname', 'phone', 'employee_no', 'is_active', 'date_joined']


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['user', 'device_id', 'ip', 'login_time', 'is_active']
    search_fields = ['user__username', 'device_id']
    list_filter = ['is_active']


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ['username', 'ip', 'login_time', 'result', 'fail_reason']
    search_fields = ['username', 'ip']
    list_filter = ['result']
