from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.users.auth_urls")),
    path("api/v1/", include("apps.users.urls")),
    path("api/v1/", include("apps.recycling.urls")),
    path("api/v1/", include("apps.gamification.urls")),
    path("api/v1/", include("apps.ai_integration.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
]
