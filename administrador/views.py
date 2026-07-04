from django.db.models import Avg, Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Estudiante, Curso, Inscripcion
from .serializer import (
    EstudianteSerializer,
    CursoSerializer,
    InscripcionSerializer,
)


class EstudianteViewSet(viewsets.ModelViewSet):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        nombre = self.request.query_params.get("nombre")
        if nombre:
            queryset = queryset.filter(nombre__icontains=nombre)
        return queryset

    @action(detail=True, methods=["get"])
    def cursos(self, request, pk=None):
        estudiante = self.get_object()
        serializer = CursoSerializer(
            estudiante.cursos.all(),
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def promedio_alto(self, request):
        estudiantes = (
            Estudiante.objects.annotate(
                promedio=Avg("inscripciones__calificacion_final")
            )
            .filter(promedio__isnull=False, promedio__gt=90)
        )
        serializer = self.get_serializer(estudiantes, many=True)
        return Response(serializer.data)


class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer

    @action(detail=True, methods=["get"])
    def estudiantes(self, request, pk=None):
        curso = self.get_object()
        estudiantes = Estudiante.objects.filter(
            inscripciones__curso=curso
        )
        serializer = EstudianteSerializer(
            estudiantes,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def populares(self, request):
        cursos = (
            Curso.objects.annotate(
                total_estudiantes=Count("inscripciones")
            )
            .filter(total_estudiantes__gt=4)
        )
        serializer = self.get_serializer(cursos, many=True)
        return Response(serializer.data)


class InscripcionViewSet(viewsets.ModelViewSet):
    queryset = Inscripcion.objects.all()
    serializer_class = InscripcionSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        estudiante_id = self.request.query_params.get("estudiante")
        curso_id = self.request.query_params.get("curso")
        if estudiante_id:
            queryset = queryset.filter(estudiante__id=estudiante_id)
        if curso_id:
            queryset = queryset.filter(curso__id=curso_id)
        return queryset