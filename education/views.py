from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from .models import Course, Lesson
from .serializers import(
    CourseSerializer, 
    CourseCreateSerializer,
    LessonSerializer
)
from .permissions import IsCourseOwner

from .serializers import (
    LessonSerializer,
    LessonCreateSerializer, 
    LessonMoveSerializer,
)

class CourseViewSet(ViewSet):
    def get_queryset(self):
        return Course.objects.filter(deleted_at=None)

    def list(self, request):
        queryset = self.get_queryset()

        is_active = request.query_params.get("is_active")
        if is_active is not None:
            if is_active.lower() == "true":
                queryset = queryset.filter(is_active=True)
            elif is_active.lower() == "false":
                queryset = queryset.filter(is_active=False)

        serializer = CourseSerializer(queryset, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = CourseCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        course = serializer.save()
        return Response(CourseSerializer(course).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)
        serializer = CourseSerializer(course)
        return Response(serializer.data)

    def update(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)

        self.check_object_permissions(request, course)  # only owner

        serializer = CourseSerializer(course, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

    def destroy(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)

        self.check_object_permissions(request, course)

        course.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)
        self.check_object_permissions(request, course)

        if course.is_active:
            return Response({"detail": "Course is already active."}, status=400)

        course.is_active = True
        course.save()

        return Response(CourseSerializer(course).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)
        self.check_object_permissions(request, course)

        if not course.is_active:
            return Response({"detail": "Course already inactive."}, status=400)

        course.is_active = False
        course.save()

        return Response(CourseSerializer(course).data)

    @action(detail=True, methods=["get"])
    def lessons(self, request, pk=None):
        course = get_object_or_404(self.get_queryset(), pk=pk)

        lessons = course.lessons.filter(deleted_at=None).order_by("order")
        serializer = LessonSerializer(lessons, many=True)

        return Response(serializer.data)


class LessonViewSet(ViewSet):
    def get_queryset(self):
        return Lesson.objects.filter(deleted_at=None)
    
    def retrieve(self, request, pk=None):
        lesson = get_object_or_404(self.get_queryset(), pk=pk)
        return Response(LessonSerializer(lesson).data)
    
    def create(self, request):
        serializer = LessonCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        lesson = serializer.save()

        if lesson.course.owner != request.user: 
            lesson.delete()
            return Response({"detail": "Not course owner. "}, status=403)
        
        return Response(LessonSerializer(lesson).data, status=201)
    
    @action(detail=True, methods=["put"])
    def move(self, request, pk=None):
        lesson = get_object_or_404(self.get_queryset(), pk=pk)
        
        if lesson.course.owner != request.user:
            return Response({"detail": "Not course owner."}, status=403)
        
        serializer = LessonMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        before_id = serializer.validated_data.get("before_lesson_id")

        lessons = lesson.course.lessons.filter(deleted_at=None).order_by("order")

        if before_id is None:
            last = lessons.last()
            new_order = last.order + 1 if last else 1
        else:
            before_lesson = get_object_or_404(lessons, pk=before_id)
            new_order = before_lesson.order - 0.001
        
        if new_order < lesson.order:
            lesson.indentation = max(0, lesson.indentation - 1)
        else: 
            lesson.indentation = min(5, lesson.indentation + 1)

        lesson.order = new_order
        lesson.save()

        return Response({"new_order": float(new_order)})
    
    def destroy(self, request, pk=None):
        lesson = get_object_or_404(self.get_queryset(), pk=pk)

        if lesson.course.owner != request.user:
            return Response({"detail": "Not Course Owner."}, status=403)
        
        lesson.soft_delete()
        return Response(status=204)
    
    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        lesson = get_object_or_404(self.get_queryset(), pk=pk)

        if lesson.course.owner != request.user:
            return Response({"detail": "Not Course Owner."}, status=403)
        lesson.is_published = True
        lesson.save()
        return Response(LessonSerializer(lesson).data)
    
    @action(detail=True, methods=["post"])
    def unpublish(self, request, pk=None):
        lesson = get_object_or_404(self.get_queryset(), pk=pk)

        if lesson.course.owner != request.user:
            return Response({"detail": "Not Course Owner."}, status=403)
        lesson.is_published = False
        lesson.save()
        return Response(LessonSerializer(lesson).data)