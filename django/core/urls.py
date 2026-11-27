from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path(
        "locacao-de-equipamentos/",
        views.equipment_rental,
        name="equipment_rental",
    ),
    path("orcamento/", views.quote_create, name="quote_create"),
    path("health/", views.health, name="health"),
]
