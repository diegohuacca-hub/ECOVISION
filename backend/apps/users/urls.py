from django.urls import path
from . import views

urlpatterns = [
    path("users/me", views.me),
    path("careers", views.careers),
    path("face/register", views.face_register),
    path("face/verify", views.face_verify),
    path("users/tutorial-done", views.tutorial_done),
]
