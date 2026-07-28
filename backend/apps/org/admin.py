from django.contrib import admin

from apps.org.models import Group, Company, Department


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'sort', 'status']
    search_fields = ['name', 'code']


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'group', 'sort', 'status']
    search_fields = ['name', 'code']
    list_filter = ['group']


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'company', 'parent', 'sort', 'status']
    search_fields = ['name', 'code']
    list_filter = ['company']
