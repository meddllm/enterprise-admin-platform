from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'groups', views.GroupViewSet, basename='org-group')
router.register(r'companies', views.CompanyViewSet, basename='org-company')
router.register(r'departments', views.DepartmentViewSet, basename='org-department')
router.register(r'user-departments', views.UserDepartmentViewSet, basename='org-user-department')
router.register(r'dept-admins', views.DepartmentAdminViewSet, basename='org-dept-admin')

urlpatterns = [
    path('org/', include(router.urls)),
]
