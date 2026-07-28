from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'roles', views.RoleViewSet, basename='role')
router.register(r'permissions', views.PermissionListViewSet, basename='permission')
router.register(r'menus', views.MenuViewSet, basename='menu')

urlpatterns = [
    path('rbac/', include(router.urls)),
    path('rbac/my-permissions/', views.MyPermissionsView.as_view()),
]
