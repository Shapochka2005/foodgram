"""
URL configuration for the Foodgram project.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from recipes.views import short_link_redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        's/<str:short_code>/',
        short_link_redirect,
        name='short-link',
    ),
    path('api/', include('users.urls')),
    path('api/auth/', include('djoser.urls.authtoken')),
    path('api/', include('recipes.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
    urlpatterns += static(
        settings.STATIC_URL, document_root=settings.STATIC_ROOT
    )

admin.site.site_header = 'Администрирование Foodgram'
admin.site.site_title = 'Foodgram'
admin.site.index_title = 'Управление проектом'
