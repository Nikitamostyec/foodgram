from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from foodgram.views import short_recipe_redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('s/<int:pk>/', short_recipe_redirect, name='short_recipe'),
    path('api/', include('api.urls')),
    path('api/', include('users.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
