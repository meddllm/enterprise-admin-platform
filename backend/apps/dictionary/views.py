from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from apps.core.viewsets import BaseModelViewSet
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.core.permissions import RbacPermission
from .models import DictType, DictEntry
from .serializers import (
    DictTypeListSerializer, DictTypeDetailSerializer, DictTypeCreateSerializer,
    DictEntrySerializer, DictEntryCreateSerializer,
)


class DictTypeViewSet(BaseModelViewSet):
    queryset = DictType.objects.all()
    permission_classes = [RbacPermission]
    permission_resource = 'dict'

    def get_serializer_class(self):
        if self.action == 'list':
            return DictTypeListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return DictTypeCreateSerializer
        return DictTypeDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dt = serializer.save()
        return ApiResponse.success(DictTypeDetailSerializer(dt).data, '字典类型创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        dt = serializer.save()
        return ApiResponse.success(DictTypeDetailSerializer(dt).data, '字典类型更新成功')

    def destroy(self, request, *args, **kwargs):
        dt = self.get_object()
        if dt.entries.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该字典类型下存在条目，请先删除所有条目')
        dt.delete()
        return ApiResponse.success(message='字典类型已删除')


class DictEntryViewSet(BaseModelViewSet):
    queryset = DictEntry.objects.select_related('dict_type').all()
    permission_classes = [RbacPermission]
    permission_resource = 'dict'

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return DictEntryCreateSerializer
        return DictEntrySerializer

    def list(self, request, *args, **kwargs):
        dict_type_id = request.query_params.get('dict_type_id')
        dict_type_code = request.query_params.get('dict_type_code')
        queryset = self.get_queryset()
        if dict_type_id:
            queryset = queryset.filter(dict_type_id=dict_type_id)
        if dict_type_code:
            queryset = queryset.filter(dict_type__code=dict_type_code)
        queryset = queryset.order_by('dict_type', 'sort')
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry = serializer.save()
        return ApiResponse.success(DictEntrySerializer(entry).data, '字典条目创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        entry = serializer.save()
        return ApiResponse.success(DictEntrySerializer(entry).data, '字典条目更新成功')

    def destroy(self, request, *args, **kwargs):
        entry = self.get_object()
        entry.delete()
        return ApiResponse.success(message='字典条目已删除')


class PublicDictEntriesView(APIView):
    """公开的字典条目查询接口，供前端下拉组件使用"""
    permission_classes = [AllowAny]

    def get(self, request):
        type_code = request.query_params.get('type')
        if not type_code:
            raise BusinessException(ErrorCode.PARAM_REQUIRED, '请提供字典类型编码(type)')

        entries = DictEntry.objects.filter(
            dict_type__code=type_code, dict_type__status=True, status=True
        ).order_by('sort')

        data = [{'code': e.code, 'label': e.label, 'css_class': e.css_class} for e in entries]
        return ApiResponse.success(data)
