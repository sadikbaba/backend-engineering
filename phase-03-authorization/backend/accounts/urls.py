from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .jwt_views import JWTLogoutView, JWTMeView, JWTRegisterView
from .role_views import AssignRoleView, RemoveRoleView
from .session_views import (
    SessionCsrfView,
    SessionLoginView,
    SessionLogoutView,
    SessionMeView,
)
from .token_views import TokenLoginView, TokenLogoutView, TokenMeView

urlpatterns = [
    path("session/login/", SessionLoginView.as_view(), name="login"),
    path("session/logout/", SessionLogoutView.as_view()),
    path("session/me/", SessionMeView.as_view()),
    path("session/csrf/", SessionCsrfView.as_view()),
    # authtoken
    path("token/login/", TokenLoginView.as_view()),
    path("token/me/", TokenMeView.as_view()),
    path("token/logout/", TokenLogoutView.as_view()),
    # jwt
    path("jwt/login/", TokenObtainPairView.as_view()),
    path("jwt/me/", JWTMeView.as_view()),
    path("jwt/refresh/", TokenRefreshView.as_view()),
    path("jwt/register/", JWTRegisterView.as_view()),
    path("jwt/logout/", JWTLogoutView.as_view()),
    # roles
    path("roles/assign/", AssignRoleView.as_view(), name="assign-role"),
    path("roles/remove/", RemoveRoleView.as_view(), name="remove-role"),
]
