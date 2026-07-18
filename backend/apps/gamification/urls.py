from django.urls import path
from . import views
from . import dashboards

urlpatterns = [
    path("pets", views.pet),
    path("pets/inventory", views.pet_inventory),
    path("pets/accessory", views.pet_accessory),
    path("ranking/general", views.ranking_general),
    path("ranking/career", views.ranking_career),
    path("ranking/classroom", views.ranking_classroom),
    path("challenges", views.challenges),
    path("achievements", views.achievements),
    path("campaigns", views.campaigns),
    path("admin/dashboard", dashboards.admin_dashboard),
    path("teacher/dashboard", dashboards.teacher_dashboard),
]
