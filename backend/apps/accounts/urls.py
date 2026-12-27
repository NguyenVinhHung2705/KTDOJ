from django.urls import path

from . import avatars, verification, views

urlpatterns = [
    path("session/", views.session, name="session"),
    path("session/presence/", views.presence, name="session-presence"),
    path("register/", views.register, name="register"),
    path("register/verify/", verification.verify, name="register-verify"),
    path("register/resend/", verification.resend, name="register-resend"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("account/profile/", views.profile, name="account-profile"),
    path("account/avatar/", views.change_avatar, name="account-avatar"),
    path("avatars/<uuid:version>.webp", avatars.avatar, name="avatar"),
    path("account/password/", views.change_password, name="account-password"),
    path("password/forgot/", views.forgot_password, name="password-forgot"),
    path("password/reset/", views.reset_password, name="password-reset"),
]
