from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Count, Avg, F
from django.contrib.auth import get_user_model
from apps.trips.models import Trip
from apps.locations.models import City

User = get_user_model()

class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAdminUser]

    @action(detail=False, methods=['get'], url_path='popular-cities')
    def popular_cities(self, request):
        # Top 5 cities by number of trip interactions (sections)
        # We need to bridge Trip -> TripSection -> City
        # TripSection.objects.values('city__name').annotate(count=Count('id')).order_by('-count')
        # Since we can't easily import TripSection dynamically or circularly if not careful, 
        # let's assume standard import works (it does).
        from apps.trips.models import TripSection
        
        data = TripSection.objects.values('city__name') \
            .annotate(visit_count=Count('id')) \
            .order_by('-visit_count')[:5]
            
        return Response(data)

    @action(detail=False, methods=['get'], url_path='trip-stats')
    def trip_stats(self, request):
        total_trips = Trip.objects.count()
        copied_trips = Trip.objects.filter(parent_trip__isnull=False).count()
        # "Most copied" trips
        most_copied = Trip.objects.filter(copy_count__gt=0).order_by('-copy_count').values('title', 'copy_count')[:5]
        
        return Response({
            'total_trips': total_trips,
            'copied_trips': copied_trips,
            'most_copied': most_copied
        })
