from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("asignaturas/", views.asignaturas_list, name="asignaturas_list"),
    path("asignaturas/nueva/", views.asignatura_create, name="asignatura_create"),
    path("asignaturas/<int:pk>/eliminar/", views.asignatura_delete, name="asignatura_delete"),
    path("recursos/", views.recursos_list, name="recursos_list"),
    path("recursos/nuevo/", views.recurso_create, name="recurso_create"),
    path("recursos/<int:pk>/eliminar/", views.recurso_delete, name="recurso_delete"),
]