from rest_framework import serializers
from .models import SysConfig


class SysConfigListSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysConfig
        fields = ['id', 'code', 'name', 'value', 'type', 'dict_type_code', 'status', 'remark', 'updated_at']


class SysConfigDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysConfig
        fields = '__all__'


class SysConfigUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysConfig
        fields = ['value', 'status', 'remark']
