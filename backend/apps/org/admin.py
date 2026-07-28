from django.contrib import admin

from apps.org.models import Group, Company, Department, UserDepartment, DepartmentAdmin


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
class DepartmentModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'company', 'parent', 'sort', 'status']
    search_fields = ['name', 'code']
    list_filter = ['company']


@admin.register(UserDepartment)
class UserDepartmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'department', 'is_primary', 'status']
    search_fields = ['user__username', 'department__name']
    list_filter = ['status', 'is_primary']


@admin.register(DepartmentAdmin)
class DepartmentAdminModelAdmin(admin.ModelAdmin):
    list_display = ['user', 'department']
    search_fields = ['user__username', 'department__name']
    list_filter = ['department']
