from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Estudiante(models.Model):
    nombre = models.CharField(max_length=100)
    email = models.EmailField(unique=True)  # No correos duplicados
    fecha_inscripcion = models.DateField()

    cursos = models.ManyToManyField(
        "Curso",
        through="Inscripcion"
    )

    def __str__(self):
        return self.nombre


class Curso(models.Model):
    nombre = models.CharField(max_length=100)
    creditos = models.PositiveIntegerField()
    profesor = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Inscripcion(models.Model):
    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name="inscripciones"
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="inscripciones"
    )
    fecha_inscripcion = models.DateField()

    calificacion_final = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["estudiante", "curso"],
                name="unique_student_course"
            )
        ]

    def __str__(self):
        return f"{self.estudiante} - {self.curso}"