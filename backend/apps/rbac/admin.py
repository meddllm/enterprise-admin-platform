from django.contrib import admin
from .models import Permission, Role


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'module', 'status', 'created_at']
    search_fields = ['code', 'name']
    list_filter = ['status', 'module']


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'status', 'created_at']
    search_fields = ['name', 'code']
    list_filter = ['status']
    filter_horizontal = ['permissions']
