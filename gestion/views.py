from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Count
from .models import Student, Course, Enrollment
from .serializers import StudentSerializer, CourseSerializer, EnrollmentSerializer, EnrollmentDetailSerializer

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

    # 1. Buscar estudiantes por nombre empleando query parameters (?name=...)
    def get_queryset(self):
        queryset = super().get_queryset()
        name_param = self.request.query_params.get('name')
        if name_param:
            queryset = queryset.filter(name__icontains=name_param)
        return queryset

    # 2. Obtener todos los cursos de un estudiante específico (/api/students/{id}/courses/)
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        student = self.get_object()
        enrollments = student.enrollments.all()
        serializer = EnrollmentDetailSerializer(enrollments, many=True)
        return Response(serializer.data)

    # 3. Obtener estudiantes con promedio mayor a 90 (/api/students/high_achievers/)
    @action(detail=False, methods=['get'])
    def high_achievers(self, request):
        students = Student.objects.annotate(
            promedio=Avg('enrollments__final_grade')
        ).filter(promedio__gt=90.0)
        
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    # 4. Obtener todos los estudiantes inscritos en un curso (/api/courses/{id}/students/)
    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        course = self.get_object()
        students = course.students.all()
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)

    # 5. Obtener cursos con más de 5 estudiantes inscritos (/api/courses/popular/)
    @action(detail=False, methods=['get'])
    def popular(self, request):
        courses = Course.objects.annotate(
            total_estudiantes=Count('students')
        ).filter(total_estudiantes__gt=5)
        
        serializer = self.get_serializer(courses, many=True)
        return Response(serializer.data)


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer