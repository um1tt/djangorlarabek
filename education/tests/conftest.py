import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from education.models import Course, Lesson

pytestmark = pytest.mark.django_db

User = get_user_model()


@pytest.fixture
def user():
    return User.objects.create_user(
        email="test@example.com",
        username="testuser",
        password="pass1234"
    )


@pytest.fixture
def second_user():
    return User.objects.create_user(
        email="another@example.com",
        username="another",
        password="pass1234"
    )


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def course(user):
    return Course.objects.create(
        title="Course 1",
        description="Desc",
        owner=user
    )


@pytest.fixture
def lesson(course):
    return Lesson.objects.create(
        course=course,
        title="L1",
        content="Body",
        order=1,
        indentation=0
    )