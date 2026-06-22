from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Student(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)  # Validación: No permite correos duplicados
    enrollment_date = models.DateField()

    def __str__(self):
        return self.name

class Course(models.Model):
    name = models.CharField(max_length=150)
    credits = models.PositiveIntegerField()
    professor = models.CharField(max_length=150)
    students = models.ManyToManyField(Student, through='Enrollment', related_name='courses')

    def __str__(self):
        return self.name

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateField()
    
    # Validación: Calificación entre 0.0 y 100.0
    final_grade = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )

    class Meta:
        # Validación: No permite inscribir al mismo estudiante en el mismo curso dos veces
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.name} - {self.course.name} ({self.final_grade})"