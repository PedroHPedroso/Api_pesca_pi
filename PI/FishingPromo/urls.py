from django.urls import path

from . import views

urlpatterns = [
    path("", views.pagina, name="catalogo"),
    path("api/equipamentos/", views.equipamentos, name="equipamentos"),
    path("api/equipamentos/<int:pk>/", views.equipamento, name="equipamento"),
]
