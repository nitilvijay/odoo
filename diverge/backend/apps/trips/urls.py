from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TripViewSet, TripSectionViewSet, TripActivityViewSet

router = DefaultRouter()
router.register(r'trips', TripViewSet, basename='trip')
router.register(r'sections', TripSectionViewSet)
router.register(r'trip-activities', TripActivityViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
