from .models import Permission, Role, Menu


class PermissionService:
    @staticmethod
    def get_user_permissions(user):
        """获取用户所有有效权限编码集合"""
        codes = set()
        for role in user.roles.filter(status=True):
            codes.update(role.permissions.filter(status=True).values_list('code', flat=True))
        codes.update(user.direct_permissions.filter(status=True).values_list('code', flat=True))
        return codes

    @staticmethod
    def has_permission(user, perm_code):
        """检查用户是否有某权限"""
        if not perm_code:
            return True
        return perm_code in PermissionService.get_user_permissions(user)

    @staticmethod
    def get_user_menus(user):
        """获取用户可见菜单树"""
        permissions = PermissionService.get_user_permissions(user)
        all_menus = Menu.objects.filter(status=True).order_by('sort')
        return PermissionService._build_tree(all_menus, permissions)

    @staticmethod
    def _build_tree(menus, permissions, parent=None):
        tree = []
        for menu in menus:
            if menu.parent_id != (parent.id if parent else None):
                continue
            if menu.type == 'button':
                continue
            if menu.permission_code and menu.permission_code not in permissions:
                if not menus.filter(parent_id=menu.id).exists():
                    continue
            item = {
                'id': menu.id, 'name': menu.name, 'path': menu.path,
                'component': menu.component, 'icon': menu.icon, 'type': menu.type,
            }
            children = PermissionService._build_tree(menus, permissions, menu)
            if children:
                item['children'] = children
            # 目录类型如果没有可见子菜单，不显示
            if menu.type == 'directory' and not children:
                continue
            tree.append(item)
        return tree
