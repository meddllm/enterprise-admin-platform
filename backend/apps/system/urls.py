from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'configs', views.SysConfigViewSet, basename='sys-config')

urlpatterns = [
    path('system/', include(router.urls)),
    path('public/config/', views.PublicConfigView.as_view()),
]
