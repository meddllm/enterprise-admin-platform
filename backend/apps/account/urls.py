from django.urls import path
from . import views

urlpatterns = [
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/refresh/', views.TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('auth/captcha/', views.CaptchaView.as_view(), name='captcha'),
    path('auth/userinfo/', views.UserInfoView.as_view(), name='userinfo'),
]
