from rest_framework import serializers
from .models import Course, Lesson
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class CustomTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        return token

class CourseSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)
    lessons_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id", "title", "description", "is_active",
            "created_at", "updated_at",
            "owner", "lessons_count", "deleted_at"
        ]

    def get_lessons_count(self, obj):
        return obj.lessons.filter(deleted_at=None).count()


class CourseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["title", "description"]

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            "id", "course", "title", "content",
            "order", "indentation",
            "is_published", "created_at", "updated_at", "deleted_at"
        ]
        read_only_fields = ["order", "course"]


class LessonCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["title", "content", "indentation"]

    def create(self, validated_data):
        request = self.context["request"]
        course_id = request.data.get("course")

        courses = Course.objects.filter(id=course_id, deleted_at=None)
        if not courses.exists():
            raise serializers.ValidationError({"course": "Course not found"})

        course = courses.first()

        first = course.lessons.filter(deleted_at=None).order_by("order").first()
        new_order = first.order - 1 if first else 1

        validated_data["course"] = course
        validated_data["order"] = new_order

        return super().create(validated_data)


class LessonMoveSerializer(serializers.Serializer):
    before_lesson_id = serializers.IntegerField(required=False, allow_null=True)
