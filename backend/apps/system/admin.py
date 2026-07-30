from django.contrib import admin
from .models import SysConfig


@admin.register(SysConfig)
class SysConfigAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'value', 'type', 'status', 'updated_at']
    search_fields = ['code', 'name']
    list_filter = ['type', 'status']
