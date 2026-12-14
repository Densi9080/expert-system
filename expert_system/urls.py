from django.urls import path
from . import views

urlpatterns = [
    path("start/", views.start_session, name="start_session"),
    path("diagnose/<int:session_id>/", views.diagnose, name="diagnose"),
    path("history/<int:session_id>/json/", views.session_history_api, name="session_history_api"),
    # API для Vue
    path("api/start/", views.api_start, name="api_start"),
    path("api/diagnose/<int:session_id>/", views.api_diagnose, name="api_diagnose"),
]