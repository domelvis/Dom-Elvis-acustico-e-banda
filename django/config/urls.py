from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("orcamento/", views.quote_create, name="quote_create"),
    path("health/", views.health, name="health"),
]
