from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.account.urls')),
    path('api/', include('apps.core.urls')),
    path('api/', include('apps.rbac.urls')),
    # SPA fallback: 所有非 /api/ 和非 /admin/ 的路径返回 Vue index.html
    re_path(r'^(?!api/|admin/).*$', TemplateView.as_view(template_name='index.html')),
]
