from django.contrib import admin
from .models import Permission, Role, Menu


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


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'path', 'sort', 'visible', 'status']
    search_fields = ['name', 'path']
    list_filter = ['type', 'visible', 'status']
