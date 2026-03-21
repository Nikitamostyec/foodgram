from django.urls import path, include
from rest_framework.routers import DefaultRouter

from users.views import UserViewSet, AuthToken, Logout

router = DefaultRouter()
router.register('users', UserViewSet, basename='users')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/token/login/', include('djoser.urls.authtoken'),
         name='login'),
    path('auth/token/logout/', include('djoser.urls.authtoken'),
         name='logout'),
]
