from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include, re_path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.account.urls')),
    path('api/', include('apps.core.urls')),
    path('api/', include('apps.rbac.urls')),
    path('api/', include('apps.org.urls')),
    path('api/', include('apps.dictionary.urls')),
    path('api/', include('apps.system.urls')),
    path('api/', include('apps.usercenter.urls')),
    # SPA fallback: 所有非 /api/ 和非 /admin/ 的路径返回 Vue index.html
    re_path(r'^(?!api/|admin/|media/).*$', TemplateView.as_view(template_name='index.html')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
