from rest_framework import serializers
from apps.account.models import UserProfile


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['nickname', 'phone', 'email', 'avatar', 'gender', 'birthday']
        extra_kwargs = {
            'nickname': {'required': False},
            'phone': {'required': False},
            'email': {'required': False},
        }


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(max_length=128)
    new_password = serializers.CharField(max_length=128)


class BindPhoneSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=11)
    code = serializers.CharField(max_length=10)


class BindEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=10)


class SendCodeSerializer(serializers.Serializer):
    target = serializers.CharField(max_length=128)  # phone or email
