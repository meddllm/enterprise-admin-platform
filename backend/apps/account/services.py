import re
import random
import logging
from datetime import datetime
from django.core.cache import cache
from rest_framework_simplejwt.tokens import RefreshToken
from apps.system.models import SysConfig
from .models import Device, LoginLog

logger = logging.getLogger('apps')
audit = logging.getLogger('audit')


class TokenService:
    """JWT Token 管理服务"""

    @staticmethod
    def create_tokens(user, device_id, ip, user_agent):
        """创建 Access + Refresh Token，管理设备会话"""
        refresh = RefreshToken.for_user(user)
        refresh['device_id'] = device_id
        refresh['user_id'] = user.id

        access = refresh.access_token
        access['device_id'] = device_id
        access['user_id'] = user.id

        # 保存或更新设备记录
        Device.objects.update_or_create(
            device_id=device_id,
            user=user,
            defaults={
                'refresh_token': str(refresh),
                'ip': ip,
                'user_agent': user_agent,
                'login_time': datetime.now(),
                'is_active': True,
            }
        )

        # 检查在线设备上限，超出则踢掉最早的设备
        max_devices = int(SysConfig.get_value('sys.session_max', 3) or 3)
        active_devices = Device.objects.filter(user=user, is_active=True).order_by('-login_time')
        if active_devices.count() > max_devices:
            for old_device in active_devices[max_devices:]:
                old_device.is_active = False
                old_device.save()
                audit.info(f'用户[{user.username}] 设备 {old_device.device_id} 被挤下线')

        return {'access': str(access), 'refresh': str(refresh)}

    @staticmethod
    def refresh_access(refresh_token_str, device_id):
        """刷新 Access Token，验证设备是否活跃"""
        refresh = RefreshToken(refresh_token_str)
        token_device_id = refresh.get('device_id')
        user_id = refresh.get('user_id')
        if token_device_id != device_id:
            raise Exception('device mismatch')
        if not Device.objects.filter(
            user_id=user_id,
            device_id=device_id,
            refresh_token=refresh_token_str,
            is_active=True,
        ).exists():
            raise Exception('设备已下线')
        access = refresh.access_token
        access['device_id'] = device_id
        access['user_id'] = user_id
        return {'access': str(access), 'refresh': str(refresh)}

    @staticmethod
    def revoke_device(user, device_id):
        """强制下线某个设备"""
        Device.objects.filter(user=user, device_id=device_id).update(is_active=False)
        audit.info(f'用户[{user.username}] 强制下线设备 {device_id}')


class SecurityService:
    """登录安全校验服务"""

    @staticmethod
    def validate_password(password, level):
        """
        密码复杂度校验
        level=1: 长度 >= 6
        level=2: 长度 >= 8，包含数字 + 字母
        level=3: 长度 >= 10，包含大写 + 小写 + 数字 + 特殊字符
        """
        if level == 1:
            return len(password) >= 6
        if level == 2:
            return len(password) >= 8 and bool(re.search(r'\d', password)) and bool(re.search(r'[a-zA-Z]', password))
        if level == 3:
            return (
                len(password) >= 10
                and bool(re.search(r'[a-z]', password))
                and bool(re.search(r'[A-Z]', password))
                and bool(re.search(r'\d', password))
                and bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
            )
        return True

    @staticmethod
    def check_lockout(username):
        """检查账号是否被锁定，返回 (is_locked, remaining_seconds)"""
        lock_key = f'login_lock:{username}'
        if cache.get(lock_key):
            ttl = cache.ttl(lock_key)
            return True, max(0, ttl)
        return False, 0

    @staticmethod
    def record_fail(username):
        """记录登录失败，达到阈值则锁定"""
        fail_key = f'login_fail:{username}'
        count = cache.get(fail_key, 0) + 1
        cache.set(fail_key, count, timeout=7200)  # 失败计数保留2小时

        if count >= 10:
            cache.set(f'login_lock:{username}', True, timeout=7200)  # 锁2小时
        elif count >= 5:
            cache.set(f'login_lock:{username}', True, timeout=900)  # 锁15分钟

    @staticmethod
    def clear_fail(username):
        """登录成功后清除失败计数和锁定状态"""
        cache.delete(f'login_fail:{username}')
        cache.delete(f'login_lock:{username}')

    @staticmethod
    def should_show_captcha(username):
        """判断是否需要显示验证码（失败次数 >= 配置阈值）"""
        captcha_after = int(SysConfig.get_value('sys.captcha_after', 3) or 3)
        fail_count = cache.get(f'login_fail:{username}', 0)
        return fail_count >= captcha_after

    @staticmethod
    def generate_captcha():
        """生成数学验证码，返回 {captcha_id, question}，答案存 Redis"""
        a = random.randint(1, 20)
        b = random.randint(1, 20)
        op = random.choice(['+', '-'])
        if op == '-':
            a, b = max(a, b), min(a, b)

        if op == '+':
            answer = str(a + b)
        else:
            answer = str(a - b)

        captcha_id = random.randint(10000, 99999)
        cache.set(f'captcha:{captcha_id}', answer, timeout=300)  # 5分钟有效

        return {'captcha_id': captcha_id, 'question': f'{a} {op} {b} = ?'}
