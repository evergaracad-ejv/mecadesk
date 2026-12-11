from django.urls import path

from .api_views import LoginAPIView, LogoutAPIView, MeAPIView, RegisterAPIView, UserListAPIView

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="api-register"),
    path("login/", LoginAPIView.as_view(), name="api-login"),
    path("logout/", LogoutAPIView.as_view(), name="api-logout"),
    path("me/", MeAPIView.as_view(), name="api-me"),
    path("users/", UserListAPIView.as_view(), name="api-users"),
]