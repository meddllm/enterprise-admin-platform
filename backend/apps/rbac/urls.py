from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'roles', views.RoleViewSet, basename='role')
router.register(r'permissions', views.PermissionListViewSet, basename='permission')

urlpatterns = [
    path('rbac/', include(router.urls)),
]
