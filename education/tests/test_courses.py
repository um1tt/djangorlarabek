import pytest
from rest_framework import status
from education.models import Course

pytestmark = pytest.mark.django_db

def test_course_list(auth_client, course):
    response = auth_client.get("/api/v1/education/courses/")
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_course_create(auth_client):
    response = auth_client.post("/api/v1/education/courses/", {
        "title": "New Course",
        "description": "Hello"
    })
    assert response.status_code == status.HTTP_201_CREATED
    assert Course.objects.count() == 1

def test_course_create_bad(auth_client):
    response = auth_client.post("/api/v1/education/courses/", {
        "title": ""
    })
    assert response.status_code == 400

def test_course_retrieve(auth_client, course):
    r = auth_client.get(f"/api/v1/education/courses/{course.id}/")
    assert r.status_code == 200
    assert r.json()["id"] == course.is_deleted

def test_course_update(auth_client, course):
    r = auth_client.put(f"/api/v1/education/courses/{course.id}/", {
        "title": "Updated",
        "description": "New desc",
        "is_active": True
    })
    assert r.status_code == 200
    course.refresh_from_db()
    assert course.title == "Updated"

def test_course_delete(auth_client, course):
    r = auth_client.delete(f"/api/v1/education/courses/{course.id}/")
    assert r.status_code == 204
    course.refresh_from_db()
    assert course.deleted_at is not None

def test_course_activate(auth_client, course):
    course.is_active = False
    course.save()

    r = auth_client.post(f"/api/v1/education/courses/{course.id}/activate/")
    assert r.status_code == 200
    course.refresh_from_db()
    assert course.is_active is True

def test_course_deactivate(auth_client, course):
    course.is_active = True
    course.save()

    r = auth_client.post(f"/api/v1/education/courses/{course.id}/deactivate/")
    assert r.status_code == 200
    course.refresh_from_db()
    assert course.is_active is False


def test_course_lessons(auth_client, course, lesson):
    r = auth_client.get(f"/api/v1/education/courses/{course.id}/lessons/")
    assert r.status_code == 200
    assert len(r.json()) == 1