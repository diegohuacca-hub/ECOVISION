from django.urls import path
from . import views
from . import admin_api

urlpatterns = [
    path("recycling/detect", views.detect),
    path("recycling", views.create_recycling),
    path("recycling/history", views.history),
    path("environment", views.environment),
    path("dashboard", views.dashboard),
    # 13.20 Administración
    path("materials", admin_api.materials),
    path("materials/<uuid:pk>", admin_api.material_detail),
    path("environment/factors", admin_api.environmental_factors),
    path("challenges/create", admin_api.create_challenge),
    path("admin/users", admin_api.admin_users),
    path("admin/users/<uuid:pk>", admin_api.admin_user_update),
    path("admin/config", admin_api.admin_config),
]
