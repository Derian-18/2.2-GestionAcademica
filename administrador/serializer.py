from rest_framework import serializers
from .models import Estudiante, Curso, Inscripcion


class EstudianteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estudiante
        fields = ["id", "nombre", "email", "fecha_inscripcion"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        qs = Estudiante.objects.filter(email=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "Ya existe un estudiante con este email."
            )
        return value


class CursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curso
        fields = ["id", "nombre", "creditos", "profesor"]
        read_only_fields = ["id"]

    def validate_creditos(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Los créditos deben ser mayor a 0."
            )
        return value


class InscripcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inscripcion
        fields = [
            "id",
            "estudiante",
            "curso",
            "fecha_inscripcion",
            "calificacion_final",
        ]
        read_only_fields = ["id"]

    def validate(self, data):
        estudiante = data.get(
            "estudiante",
            getattr(self.instance, "estudiante", None)
        )
        curso = data.get(
            "curso",
            getattr(self.instance, "curso", None)
        )

        qs = Inscripcion.objects.filter(
            estudiante=estudiante,
            curso=curso,
        )
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise serializers.ValidationError(
                "El estudiante ya está inscrito en este curso."
            )

        return data