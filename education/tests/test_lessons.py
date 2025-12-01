from rest_framework import status
from education.models import Lesson
import pytest

pytestmark = pytest.mark.django_db

def test_lesson_create(auth_client, course):
    r = auth_client.post("/api/v1/education/lessons/", {
        "title": "Lesson A",
        "content": "Text",
        "indentation": 0,
        "course": course.id
    })
    assert r.status_code == 201
    assert Lesson.objects.count() == 1


def test_lesson_create_bad(auth_client):
    r = auth_client.post("/api/v1/education/lessons/", {
        "title": ""
    })
    assert r.status_code == 400


def test_lesson_move(auth_client, lesson, course):
    r = auth_client.put(f"/api/v1/education/lessons/{lesson.id}/move/", {
        "before_lesson_id": None
    })

    assert r.status_code == 200
    lesson.refresh_from_db()
    assert lesson.order > 0  # now last


def test_lesson_delete(auth_client, lesson):
    r = auth_client.delete(f"/api/v1/education/lessons/{lesson.id}/")
    assert r.status_code == 204
    lesson.refresh_from_db()
    assert lesson.deleted_at is not None


def test_lesson_publish(auth_client, lesson):
    r = auth_client.post(f"/api/v1/education/lessons/{lesson.id}/publish/")
    assert r.status_code == 200
    lesson.refresh_from_db()
    assert lesson.is_published is True


def test_lesson_unpublish(auth_client, lesson):
    r = auth_client.post(f"/api/v1/education/lessons/{lesson.id}/unpublish/")
    assert r.status_code == 200
    lesson.refresh_from_db()
    assert lesson.is_published is False
