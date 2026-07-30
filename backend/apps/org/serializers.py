from rest_framework import serializers
from .models import Group, Company, Department, UserDepartment, DepartmentAdmin


# ── Group ────────────────────────────────────────────────────────────

class GroupListSerializer(serializers.ModelSerializer):
    company_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ['id', 'name', 'code', 'short_name', 'sort', 'status', 'company_count', 'created_at']

    def get_company_count(self, obj):
        return obj.companies.count()


class GroupDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name', 'code', 'short_name', 'sort', 'status', 'created_at']


class GroupCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['name', 'code', 'short_name', 'sort', 'status']


# ── Company ──────────────────────────────────────────────────────────

class CompanyListSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)
    department_count = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = ['id', 'name', 'code', 'short_name', 'group', 'group_name', 'sort', 'status', 'department_count', 'created_at']

    def get_department_count(self, obj):
        return obj.departments.count()


class CompanyDetailSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)
    group_code = serializers.CharField(source='group.code', read_only=True)

    class Meta:
        model = Company
        fields = ['id', 'name', 'code', 'short_name', 'group', 'group_name', 'group_code', 'sort', 'status', 'created_at']


class CompanyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['name', 'code', 'short_name', 'group', 'sort', 'status']


# ── Department ───────────────────────────────────────────────────────

class DepartmentListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children_count = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'company', 'company_name', 'parent', 'parent_name',
                  'sort', 'status', 'children_count', 'user_count', 'created_at']

    def get_children_count(self, obj):
        return obj.children.count()

    def get_user_count(self, obj):
        return obj.user_departments.filter(status='active').count()


class DepartmentDetailSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)

    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'company', 'company_name', 'parent', 'parent_name',
                  'sort', 'status', 'created_at']


class DepartmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['name', 'code', 'company', 'parent', 'sort', 'status']


class DepartmentTreeSerializer(serializers.ModelSerializer):
    """递归树形序列化器"""
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'company', 'parent', 'sort', 'status', 'children']

    def get_children(self, obj):
        children = obj.children.filter(status=True).order_by('sort')
        return DepartmentTreeSerializer(children, many=True).data if children.exists() else []


# ── UserDepartment ──────────────────────────────────────────────────

class UserDepartmentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    user_employee_no = serializers.CharField(source='user.employee_no', read_only=True)
    user_position = serializers.CharField(source='user.position', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = UserDepartment
        fields = ['id', 'user', 'user_name', 'user_nickname', 'user_employee_no', 'user_position',
                  'department', 'department_name', 'is_primary', 'status', 'created_at']


class UserDepartmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserDepartment
        fields = ['user', 'department', 'is_primary', 'status']


# ── DepartmentAdmin ─────────────────────────────────────────────────

class DepartmentAdminSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = DepartmentAdmin
        fields = ['id', 'user', 'user_name', 'department', 'department_name', 'created_at']
