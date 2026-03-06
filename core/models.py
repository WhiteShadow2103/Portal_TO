from django.db import models

class Asignatura(models.Model):
    nombre = models.CharField(max_length=150)
    semestre = models.CharField(max_length=20, blank=True, null=True)
    docente = models.CharField(max_length=150, blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre


class Etiqueta(models.Model):
    CATEGORIAS = [
        ("area", "Área"),
        ("ciclo_vital", "Ciclo vital"),
        ("modelo", "Modelo"),
        ("tipo", "Tipo"),
        ("contexto", "Contexto"),
        ("formato", "Formato"),
    ]

    nombre = models.CharField(max_length=100)
    categoria = models.CharField(max_length=30, choices=CATEGORIAS)

    def __str__(self):
        return f"{self.nombre} ({self.categoria})"


class Recurso(models.Model):
    TIPOS_RECURSO = [
        ("clase", "Clase"),
        ("pauta", "Pauta"),
        ("actividad", "Actividad"),
        ("modelo_teorico", "Modelo teórico"),
        ("apunte", "Apunte"),
        ("otro", "Otro"),
    ]

    asignatura = models.ForeignKey(
        Asignatura, on_delete=models.SET_NULL, null=True, blank=True
    )
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True, null=True)
    tipo_recurso = models.CharField(
        max_length=30, choices=TIPOS_RECURSO, default="clase"
    )
    archivo = models.FileField(upload_to="recursos/", blank=True, null=True)
    etiquetas = models.ManyToManyField(Etiqueta, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo