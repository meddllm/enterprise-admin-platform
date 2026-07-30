from django.contrib import admin
from .models import DictType, DictEntry


@admin.register(DictType)
class DictTypeAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'status', 'remark']
    search_fields = ['code', 'name']


@admin.register(DictEntry)
class DictEntryAdmin(admin.ModelAdmin):
    list_display = ['code', 'label', 'dict_type', 'sort', 'status']
    search_fields = ['code', 'label']
    list_filter = ['dict_type', 'status']
