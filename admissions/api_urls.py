from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import api_views

router = DefaultRouter()
router.register('courses', api_views.CourseViewSet, basename='api-course')
router.register('my-applications', api_views.MyApplicationViewSet, basename='api-my-application')

urlpatterns = [
    path('status/', api_views.status_lookup, name='api-status'),
    path('', include(router.urls)),
]
