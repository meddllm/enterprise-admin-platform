from django.urls import path
from . import views

urlpatterns = [
    path('usercenter/profile/', views.ProfileView.as_view()),
    path('usercenter/password/', views.ChangePasswordView.as_view()),
    path('usercenter/send-code/', views.SendCodeView.as_view()),
    path('usercenter/bind-phone/', views.BindPhoneView.as_view()),
    path('usercenter/bind-email/', views.BindEmailView.as_view()),
    path('usercenter/security-overview/', views.SecurityOverviewView.as_view()),
    path('usercenter/devices/', views.DeviceListView.as_view()),
    path('usercenter/devices/<str:device_id>/', views.KickDeviceView.as_view()),
    path('usercenter/login-history/', views.LoginHistoryView.as_view()),
]
