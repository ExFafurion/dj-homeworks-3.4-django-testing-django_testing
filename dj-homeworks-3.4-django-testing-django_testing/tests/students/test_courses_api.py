[file content begin]
import pytest
from model_bakery import baker
from rest_framework.test import APIClient
from rest_framework import status
from django.urls import reverse
from students.models import Course, Student


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def course_factory():
    def factory(**kwargs):
        return baker.make(Course, **kwargs)
    return factory


@pytest.fixture
def student_factory():
    def factory(**kwargs):
        return baker.make(Student, **kwargs)
    return factory


@pytest.mark.django_db
def test_get_course(api_client, course_factory):
    """Проверка получения первого курса (retrieve-логика)"""
    course = course_factory()
    url = reverse('courses-detail', args=[course.id])
    response = api_client.get(url)
    
    assert response.status_code == status.HTTP_200_OK
    assert response.data['id'] == course.id
    assert response.data['name'] == course.name


@pytest.mark.django_db
def test_list_courses(api_client, course_factory):
    """Проверка получения списка курсов (list-логика)"""
    course1 = course_factory()
    course2 = course_factory()
    
    url = reverse('courses-list')
    response = api_client.get(url)
    
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 2
    assert response.data[0]['id'] == course1.id or response.data[0]['id'] == course2.id


@pytest.mark.django_db
def test_filter_course_by_id(api_client, course_factory):
    """Проверка фильтрации списка курсов по id"""
    course1 = course_factory()
    course_factory()
    course_factory()
    
    url = reverse('courses-list')
    response = api_client.get(url, {'id': course1.id})
    
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]['id'] == course1.id


@pytest.mark.django_db
def test_filter_course_by_name(api_client, course_factory):
    """Проверка фильтрации списка курсов по name"""
    course1 = course_factory(name='Математика')
    course_factory(name='Физика')
    course_factory(name='Химия')
    
    url = reverse('courses-list')
    response = api_client.get(url, {'name': 'Математика'})
    
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]['name'] == 'Математика'
    assert response.data[0]['id'] == course1.id


@pytest.mark.django_db
def test_create_course(api_client):
    """Тест успешного создания курса"""
    url = reverse('courses-list')
    data = {'name': 'Новый курс'}
    
    response = api_client.post(url, data, format='json')
    
    assert response.status_code == status.HTTP_201_CREATED
    assert Course.objects.count() == 1
    assert Course.objects.get().name == 'Новый курс'


@pytest.mark.django_db
def test_update_course(api_client, course_factory):
    """Тест успешного обновления курса"""
    course = course_factory(name='Старое название')
    url = reverse('courses-detail', args=[course.id])
    data = {'name': 'Новое название'}
    
    response = api_client.patch(url, data, format='json')
    
    assert response.status_code == status.HTTP_200_OK
    course.refresh_from_db()
    assert course.name == 'Новое название'


@pytest.mark.django_db
def test_delete_course(api_client, course_factory):
    """Тест успешного удаления курса"""
    course = course_factory()
    url = reverse('courses-detail', args=[course.id])
    
    response = api_client.delete(url)
    
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert Course.objects.count() == 0