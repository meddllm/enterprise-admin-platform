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
