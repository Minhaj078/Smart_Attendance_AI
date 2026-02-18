from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from . import views

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth
    path("", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Pages
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("attendance/", views.attendance_view, name="attendance"),

    # API / AJAX
    path("api/students/", views.get_students, name="get_students"),
    path("api/ai-detect/", views.camera_ai_detect, name="camera_ai_detect"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
