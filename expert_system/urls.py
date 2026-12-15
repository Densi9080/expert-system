from django.urls import path
from . import views

urlpatterns = [
    path("start/", views.start_session, name="start_session"),
    path("diagnose/<int:session_id>/", views.diagnose, name="diagnose"),
    path("history/<int:session_id>/json/", views.session_history_api, name="session_history_api"),
    # API для Vue
    path("api/start/", views.api_start, name="api_start"),
    path("api/diagnose/<int:session_id>/", views.api_diagnose, name="api_diagnose"),
    path("api/me/", views.api_me, name="api_me"),
    path("api/register/", views.api_register, name="api_register"),
    path("api/csrf/", views.api_csrf, name="api_csrf"),
    path("api/login/", views.api_login, name="api_login"),
    path("api/sessions/", views.api_sessions, name="api_sessions"),
    path("api/explain/<int:session_id>/", views.api_explain, name="api_explain"),
]