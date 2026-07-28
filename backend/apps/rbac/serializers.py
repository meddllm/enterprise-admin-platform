from rest_framework import serializers
from .models import Role, Permission, Menu


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'module', 'status']


class RoleListSerializer(serializers.ModelSerializer):
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'status', 'remark', 'permission_count', 'created_at']

    def get_permission_count(self, obj):
        return obj.permissions.count()


class RoleDetailSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'status', 'remark', 'permissions', 'created_at']


class RoleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['name', 'code', 'status', 'remark']


class MenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = Menu
        fields = ['id', 'parent', 'name', 'path', 'component', 'icon', 'sort', 'type',
                  'permission_code', 'visible', 'keep_alive', 'status']
