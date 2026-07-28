import logging
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.exceptions import (
    ValidationError, AuthenticationFailed, NotAuthenticated,
    PermissionDenied, NotFound
)
from .error_codes import ErrorCode
from .response import ApiResponse

logger = logging.getLogger('apps')


class BusinessException(Exception):
    """业务异常，由中间件或视图层捕获"""
    def __init__(self, code, message, data=None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)


def custom_exception_handler(exc, context):
    """DRF 异常处理器：将 DRF 异常映射到业务错误码"""
    # 先让 DRF 处理
    response = drf_exception_handler(exc, context)

    if response is not None:
        # 映射 DRF 异常到业务错误码
        mapping = {
            ValidationError: (ErrorCode.PARAM_INVALID, '参数校验失败'),
            AuthenticationFailed: (ErrorCode.TOKEN_INVALID, '认证失败'),
            NotAuthenticated: (ErrorCode.UNAUTHENTICATED, '请先登录'),
            PermissionDenied: (ErrorCode.PERMISSION_DENIED, '无此操作权限'),
            NotFound: (ErrorCode.NOT_FOUND, '资源不存在'),
        }
        for exc_cls, (code, default_msg) in mapping.items():
            if isinstance(exc, exc_cls):
                response.data = {
                    'code': code,
                    'data': None,
                    'message': str(exc) if str(exc) else default_msg,
                }
                response['Content-Type'] = 'application/json'
                return response

    # 业务异常
    if isinstance(exc, BusinessException):
        return ApiResponse.error(exc.code, exc.message, exc.data)

    # 未处理异常
    logger.exception(f'Unhandled exception: {exc}')
    return ApiResponse.error(ErrorCode.INTERNAL_ERROR, '系统内部错误')
