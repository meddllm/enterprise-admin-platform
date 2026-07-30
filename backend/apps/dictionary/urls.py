from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'dict-types', views.DictTypeViewSet, basename='dict-type')
router.register(r'dict-entries', views.DictEntryViewSet, basename='dict-entry')

urlpatterns = [
    path('dict/', include(router.urls)),
    path('dict/entries-by-type/', views.PublicDictEntriesView.as_view()),
]
