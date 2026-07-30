import re
import random
import logging
from PIL import Image, UnidentifiedImageError
from rest_framework.views import APIView
from django.conf import settings
from django.core.cache import cache
from django.contrib.auth.hashers import check_password
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.account.models import Device, LoginLog
from apps.account.services import TokenService, SecurityService
from apps.account.serializers import UserInfoSerializer
from apps.system.models import SysConfig
from .serializers import (
    ProfileUpdateSerializer,
    ChangePasswordSerializer,
    BindPhoneSerializer,
    BindEmailSerializer,
    SendCodeSerializer,
)

logger = logging.getLogger('apps')
audit = logging.getLogger('audit')


# ── Profile ───────────────────────────────────────────────────────

class ProfileView(APIView):
    def get(self, request):
        serializer = UserInfoSerializer(request.user)
        return ApiResponse.success(serializer.data)

    def put(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        audit.info(f'用户[{user.username}] 更新了个人资料')
        return ApiResponse.success(UserInfoSerializer(user).data, '资料更新成功')

    def post(self, request):
        """上传头像"""
        if 'avatar' not in request.FILES:
            raise BusinessException(ErrorCode.PARAM_REQUIRED, '请选择头像文件')
        avatar = request.FILES['avatar']
        max_size = 2 * 1024 * 1024
        if avatar.size > max_size:
            raise BusinessException(ErrorCode.PARAM_INVALID, '头像大小不能超过2MB')

        allowed_types = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
        if avatar.content_type not in allowed_types:
            raise BusinessException(ErrorCode.PARAM_INVALID, '仅支持 JPG、PNG、GIF、WEBP 图片')

        try:
            image = Image.open(avatar)
            image.verify()
            avatar.seek(0)
        except (UnidentifiedImageError, OSError):
            raise BusinessException(ErrorCode.PARAM_INVALID, '头像文件不是有效图片')

        user = request.user
        user.avatar = avatar
        user.save()
        audit.info(f'用户[{user.username}] 更换了头像')
        return ApiResponse.success(UserInfoSerializer(user).data, '头像更新成功')


# ── Change Password ────────────────────────────────────────────────

class ChangePasswordView(APIView):
    def put(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.check_password(data['old_password']):
            raise BusinessException(ErrorCode.PARAM_INVALID, '原密码不正确')

        # 从系统配置读取密码复杂度级别
        try:
            pwd_level = int(SysConfig.get_value('sys.pwd_level', 2) or 2)
        except (ValueError, TypeError):
            pwd_level = 2

        if not SecurityService.validate_password(data['new_password'], pwd_level):
            level_desc = {1: '至少6位字符', 2: '至少8位，包含数字+字母', 3: '至少10位，包含大小写+数字+特殊字符'}
            raise BusinessException(ErrorCode.PARAM_INVALID, f'新密码复杂度不足（要求: {level_desc.get(pwd_level, "未知")}）')

        user.set_password(data['new_password'])
        user.save()
        audit.info(f'用户[{user.username}] 修改了密码')

        # 修改密码后强制所有设备重新登录
        Device.objects.filter(user=user).update(is_active=False)

        return ApiResponse.success(message='密码修改成功，请重新登录')


# ── Send Verification Code ─────────────────────────────────────────

class SendCodeView(APIView):
    """发送验证码（模拟：数字验证码存入 Redis）"""
    def post(self, request):
        serializer = SendCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target = serializer.validated_data['target']

        code = str(random.randint(100000, 999999))
        key = f'bind_code:{request.user.id}:{target}'
        cache.set(key, code, timeout=300)  # 5分钟有效

        # 模拟发送（生产环境替换为短信/邮件服务）
        logger.info(f'[模拟] 验证码已发送至 {target}: {code}')
        response_data = {'target': target, 'expires_in': 300}
        if settings.DEBUG:
            response_data['debug_code'] = code

        return ApiResponse.success(response_data, message=f'验证码已发送至 {target}')


# ── Bind Phone ─────────────────────────────────────────────────────

class BindPhoneView(APIView):
    def put(self, request):
        serializer = BindPhoneSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        code_key = f'bind_code:{request.user.id}:{data["phone"]}'
        stored_code = cache.get(code_key)
        if not stored_code or stored_code != data['code']:
            raise BusinessException(ErrorCode.CAPTCHA_ERROR, '验证码错误或已过期')

        # 检查手机号是否被其他用户占用
        from apps.account.models import UserProfile
        if UserProfile.objects.filter(phone=data['phone']).exclude(id=request.user.id).exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该手机号已被其他用户绑定')

        request.user.phone = data['phone']
        request.user.save()
        cache.delete(code_key)
        audit.info(f'用户[{request.user.username}] 绑定了手机号: {data["phone"]}')
        return ApiResponse.success(message='手机号绑定成功')


# ── Bind Email ─────────────────────────────────────────────────────

class BindEmailView(APIView):
    def put(self, request):
        serializer = BindEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        code_key = f'bind_code:{request.user.id}:{data["email"]}'
        stored_code = cache.get(code_key)
        if not stored_code or stored_code != data['code']:
            raise BusinessException(ErrorCode.CAPTCHA_ERROR, '验证码错误或已过期')

        # 检查邮箱是否被其他用户占用
        from apps.account.models import UserProfile
        if UserProfile.objects.filter(email=data['email']).exclude(id=request.user.id).exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该邮箱已被其他用户绑定')

        request.user.email = data['email']
        request.user.save()
        cache.delete(code_key)
        audit.info(f'用户[{request.user.username}] 绑定了邮箱: {data["email"]}')
        return ApiResponse.success(message='邮箱绑定成功')


# ── Security Overview ──────────────────────────────────────────────

class SecurityOverviewView(APIView):
    def get(self, request):
        user = request.user

        # 密码强度评估
        pwd_score = self._assess_password(user.password)

        # 安全评分
        score = 0
        details = []

        # 密码强度
        if pwd_score >= 3:
            score += 30
            details.append({'key': 'password', 'label': '密码强度', 'status': 'good', 'score': 30, 'desc': '密码强度良好'})
        elif pwd_score >= 2:
            score += 15
            details.append({'key': 'password', 'label': '密码强度', 'status': 'medium', 'score': 15, 'desc': '密码强度中等，建议增强'})
        else:
            details.append({'key': 'password', 'label': '密码强度', 'status': 'bad', 'score': 5, 'desc': '密码强度较弱，建议修改'})

        # 手机绑定
        if user.phone:
            score += 25
            masked = user.phone[:3] + '****' + user.phone[-4:]
            details.append({'key': 'phone', 'label': '手机绑定', 'status': 'good', 'score': 25, 'desc': f'已绑定: {masked}'})
        else:
            details.append({'key': 'phone', 'label': '手机绑定', 'status': 'bad', 'score': 0, 'desc': '未绑定手机'})

        # 邮箱绑定
        if user.email:
            score += 25
            parts = user.email.split('@')
            masked = parts[0][:2] + '***@' + parts[1]
            details.append({'key': 'email', 'label': '邮箱绑定', 'status': 'good', 'score': 25, 'desc': f'已绑定: {masked}'})
        else:
            details.append({'key': 'email', 'label': '邮箱绑定', 'status': 'bad', 'score': 0, 'desc': '未绑定邮箱'})

        # 最近登录
        last_login = LoginLog.objects.filter(user=user, result='success').order_by('-login_time').first()
        if last_login:
            details.append({
                'key': 'last_login', 'label': '最近登录', 'status': 'info',
                'score': 0, 'desc': f'{last_login.login_time.strftime("%Y-%m-%d %H:%M")}  来自 {last_login.ip}'
            })

        level = 'high' if score >= 80 else 'medium' if score >= 40 else 'low'

        return ApiResponse.success({
            'score': score,
            'level': level,
            'details': details,
        })

    def _assess_password(self, hashed_pwd):
        """根据哈希密码估算强度（无法逆向, 返回存储的强度估算）"""
        # Django PBKDF2 无法逆向 — 返回中级作为默认
        return 2


# ── Devices ────────────────────────────────────────────────────────

class DeviceListView(APIView):
    def get(self, request):
        devices = Device.objects.filter(user=request.user, is_active=True).order_by('-login_time')
        data = [{
            'id': d.id,
            'device_id': d.device_id,
            'ip': d.ip,
            'user_agent': d.user_agent,
            'login_time': d.login_time.strftime('%Y-%m-%d %H:%M:%S') if d.login_time else '',
            'is_current': d.device_id == request.device_id,
        } for d in devices]
        return ApiResponse.success(data)


class KickDeviceView(APIView):
    def delete(self, request, device_id):
        TokenService.revoke_device(request.user, device_id)
        return ApiResponse.success(message='设备已下线')


# ── Login History ──────────────────────────────────────────────────

class LoginHistoryView(APIView):
    def get(self, request):
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))

        queryset = LoginLog.objects.filter(user=request.user).order_by('-login_time')
        total = queryset.count()
        start = (page - 1) * page_size
        logs = queryset[start:start + page_size]

        data = [{
            'id': l.id,
            'ip': l.ip,
            'user_agent': l.user_agent,
            'login_time': l.login_time.strftime('%Y-%m-%d %H:%M:%S') if l.login_time else '',
            'result': l.result,
            'fail_reason': l.fail_reason,
        } for l in logs]

        return ApiResponse.success({
            'items': data,
            'total': total,
            'page': page,
            'page_size': page_size,
        })
