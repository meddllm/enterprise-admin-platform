from django.contrib import admin
from .models import Permission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'module', 'status', 'created_at']
    search_fields = ['code', 'name']
    list_filter = ['status', 'module']
