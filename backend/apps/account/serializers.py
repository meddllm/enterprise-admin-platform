from rest_framework import serializers
from .models import UserProfile


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=128)
    captcha_id = serializers.IntegerField(required=False)
    captcha_code = serializers.CharField(max_length=10, required=False)
    device_id = serializers.CharField(max_length=64)


class UserInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'username', 'nickname', 'phone', 'email', 'avatar',
                  'employee_no', 'position', 'gender', 'birthday', 'date_joined']


class UserListSerializer(serializers.ModelSerializer):
    """用户列表（不含敏感字段）"""
    roles = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['id', 'username', 'nickname', 'phone', 'employee_no',
                  'status', 'date_joined', 'roles']

    def get_roles(self, obj):
        return list(obj.roles.filter(status=True).values_list('id', flat=True))


class UserDetailSerializer(serializers.ModelSerializer):
    """用户详情"""
    roles = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['id', 'username', 'nickname', 'phone', 'email', 'avatar',
                  'employee_no', 'position', 'gender', 'birthday', 'status',
                  'date_joined', 'roles']

    def get_roles(self, obj):
        return [{'id': r.id, 'name': r.name, 'code': r.code}
                for r in obj.roles.filter(status=True)]


class UserCreateSerializer(serializers.ModelSerializer):
    """创建用户"""
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = UserProfile
        fields = ['username', 'password', 'nickname', 'phone', 'email',
                  'employee_no', 'position', 'gender', 'status']

    def create(self, validated_data):
        password = validated_data.pop('password')
        status = validated_data.get('status', True)
        user = UserProfile(**validated_data)
        user.is_active = status
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """更新用户（密码可选）"""
    password = serializers.CharField(write_only=True, min_length=6, required=False)

    class Meta:
        model = UserProfile
        fields = ['username', 'password', 'nickname', 'phone', 'email',
                  'employee_no', 'position', 'gender', 'status']

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if 'status' in validated_data:
            instance.is_active = validated_data['status']
        if password:
            instance.set_password(password)
        instance.save()
        return instance
