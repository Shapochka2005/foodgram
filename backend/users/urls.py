from django.urls import path

from .views import UserViewSet

urlpatterns = [
    path(
        'users/',
        UserViewSet.as_view({'get': 'list', 'post': 'create'}),
        name='user-list',
    ),
    path(
        'users/me/',
        UserViewSet.as_view({'get': 'me'}),
        name='user-me',
    ),
    path(
        'users/me/avatar/',
        UserViewSet.as_view({'put': 'avatar', 'delete': 'delete_avatar'}),
        name='user-avatar',
    ),
    path(
        'users/set_password/',
        UserViewSet.as_view({'post': 'set_password'}),
        name='user-set-password',
    ),
    path(
        'users/subscriptions/',
        UserViewSet.as_view({'get': 'subscriptions'}),
        name='user-subscriptions',
    ),
    path(
        'users/<int:pk>/',
        UserViewSet.as_view({'get': 'retrieve'}),
        name='user-detail',
    ),
    path(
        'users/<int:pk>/subscribe/',
        UserViewSet.as_view({'post': 'subscribe', 'delete': 'unsubscribe'}),
        name='user-subscribe',
    ),
]
