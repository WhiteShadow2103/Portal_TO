# core/views.py
from django.shortcuts import render, redirect
from .models import Asignatura, Recurso, Etiqueta
from django.db.models import Q
from django.http import JsonResponse


def dashboard(request):
    total_asignaturas = Asignatura.objects.count()
    total_recursos = Recurso.objects.count()
    ultimos_recursos = Recurso.objects.order_by("-fecha_creacion")[:5]

    context = {
        "total_asignaturas": total_asignaturas,
        "total_recursos": total_recursos,
        "ultimos_recursos": ultimos_recursos,
    }
    return render(request, "core/dashboard.html", context)


def asignaturas_list(request):
    asignaturas = Asignatura.objects.all().order_by("nombre")
    return render(request, "core/asignaturas_list.html", {"asignaturas": asignaturas})


def asignatura_create(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        semestre = request.POST.get("semestre")
        docente = request.POST.get("docente")
        descripcion = request.POST.get("descripcion")

        asignatura = Asignatura.objects.create(
            nombre=nombre,
            semestre=semestre,
            docente=docente,
            descripcion=descripcion,
        )
        if request.META.get("HTTP_X_REQUESTED_WITH") == "XMLHttpRequest":
            return JsonResponse({
                "created": True,
                "item": {
                    "id": asignatura.id,
                    "nombre": asignatura.nombre,
                    "semestre": asignatura.semestre or "",
                    "docente": asignatura.docente or "",
                },
            })
        return redirect("asignaturas_list")

    return render(request, "core/asignatura_form.html")


def asignatura_delete(request, pk):
    if request.method == "POST":
        Asignatura.objects.filter(pk=pk).delete()
        if request.META.get("HTTP_X_REQUESTED_WITH") == "XMLHttpRequest":
            return JsonResponse({"deleted": True})
    return redirect("asignaturas_list")


def recursos_list(request):
    query = request.GET.get("q", "")
    tipo = request.GET.get("tipo", "")
    asignatura_id = request.GET.get("asignatura", "")

    recursos = Recurso.objects.all().select_related("asignatura")

    if query:
        recursos = recursos.filter(
            Q(titulo__icontains=query) | Q(descripcion__icontains=query)
        )
    if tipo:
        recursos = recursos.filter(tipo_recurso=tipo)
    if asignatura_id:
        recursos = recursos.filter(asignatura_id=asignatura_id)

    asignaturas = Asignatura.objects.all().order_by("nombre")
    etiquetas = Etiqueta.objects.all()

    context = {
        "recursos": recursos,
        "asignaturas": asignaturas,
        "etiquetas": etiquetas,
        "query": query,
        "tipo": tipo,
        "asignatura_id": asignatura_id,
    }
    return render(request, "core/recursos_list.html", context)


def recurso_create(request):
    asignaturas = Asignatura.objects.all()
    etiquetas = Etiqueta.objects.all()

    if request.method == "POST":
        titulo = request.POST.get("titulo")
        descripcion = request.POST.get("descripcion")
        tipo_recurso = request.POST.get("tipo_recurso")
        asignatura_id = request.POST.get("asignatura") or None
        archivo = request.FILES.get("archivo")
        etiquetas_ids = request.POST.getlist("etiquetas")

        recurso = Recurso.objects.create(
            titulo=titulo,
            descripcion=descripcion,
            tipo_recurso=tipo_recurso,
            asignatura_id=asignatura_id,
            archivo=archivo,
        )

        if etiquetas_ids:
            recurso.etiquetas.set(etiquetas_ids)

        if request.META.get("HTTP_X_REQUESTED_WITH") == "XMLHttpRequest":
            asignatura_nombre = recurso.asignatura.nombre if recurso.asignatura else ""
            archivo_url = recurso.archivo.url if recurso.archivo else ""
            return JsonResponse({
                "created": True,
                "item": {
                    "id": recurso.id,
                    "titulo": recurso.titulo,
                    "asignatura": asignatura_nombre,
                    "tipo": recurso.get_tipo_recurso_display(),
                    "archivo_url": archivo_url,
                },
            })

        return redirect("recursos_list")

    context = {
        "asignaturas": asignaturas,
        "etiquetas": etiquetas,
    }
    return render(request, "core/recurso_form.html", context)


def recurso_delete(request, pk):
    if request.method == "POST":
        Recurso.objects.filter(pk=pk).delete()
        if request.META.get("HTTP_X_REQUESTED_WITH") == "XMLHttpRequest":
            return JsonResponse({"deleted": True})
    return redirect("recursos_list")