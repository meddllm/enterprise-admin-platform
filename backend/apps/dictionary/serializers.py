from rest_framework import serializers
from .models import DictType, DictEntry


class DictEntrySerializer(serializers.ModelSerializer):
    dict_type_name = serializers.CharField(source='dict_type.name', read_only=True)
    dict_type_code = serializers.CharField(source='dict_type.code', read_only=True)

    class Meta:
        model = DictEntry
        fields = ['id', 'dict_type', 'dict_type_name', 'dict_type_code', 'code', 'label', 'sort', 'status', 'css_class', 'remark']


class DictEntryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DictEntry
        fields = ['dict_type', 'code', 'label', 'sort', 'status', 'css_class', 'remark']


class DictTypeListSerializer(serializers.ModelSerializer):
    entry_count = serializers.SerializerMethodField()

    class Meta:
        model = DictType
        fields = ['id', 'code', 'name', 'status', 'remark', 'entry_count', 'created_at']

    def get_entry_count(self, obj):
        return obj.entries.count()


class DictTypeDetailSerializer(serializers.ModelSerializer):
    entries = DictEntrySerializer(many=True, read_only=True)

    class Meta:
        model = DictType
        fields = ['id', 'code', 'name', 'status', 'remark', 'entries', 'created_at']


class DictTypeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DictType
        fields = ['code', 'name', 'status', 'remark']
