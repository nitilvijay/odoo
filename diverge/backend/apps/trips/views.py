from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Trip, TripSection, TripActivity
from .serializers import TripSerializer, TripSectionSerializer, TripActivitySerializer
from .services import validate_trip, fork_trip, copy_trip
from django.db.models import Q

class IsOwnerOrCollaborator(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user == obj.owner:
            return True
        if obj.collaborators.filter(user=request.user).exists():
            return True 
        return obj.is_public and request.method in permissions.SAFE_METHODS

class TripViewSet(viewsets.ModelViewSet):
    serializer_class = TripSerializer
    permission_classes = (permissions.IsAuthenticated,) 
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['copy_count', 'created_at', 'start_date']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        return Trip.objects.filter(
            Q(owner=user) | Q(collaborators__user=user) | Q(is_public=True)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'])
    def validate(self, request, pk=None):
        result = validate_trip(pk)
        return Response(result)

    @action(detail=True, methods=['post'])
    def fork(self, request, pk=None):
        trip = self.get_object()
        new_trip = fork_trip(trip, request.user)
        serializer = self.get_serializer(new_trip)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def copy(self, request, pk=None):
        trip = self.get_object()
        new_trip = copy_trip(trip, request.user)
        serializer = self.get_serializer(new_trip)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='add-collaborator')
    def add_collaborator(self, request, pk=None):
        trip = self.get_object()
        # Only owner can add collaborators
        if trip.owner != request.user:
            return Response({'detail': 'Only the owner can add collaborators.'}, status=status.HTTP_403_FORBIDDEN)
            
        username = request.data.get('username')
        role = request.data.get('role', 'viewer')
        
        from django.contrib.auth import get_user_model
        from .models import Collaborator
        User = get_user_model()
        
        try:
            user_to_add = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
            
        if user_to_add == trip.owner:
             return Response({'detail': 'Owner cannot be a collaborator.'}, status=status.HTTP_400_BAD_REQUEST)

        collaborator, created = Collaborator.objects.get_or_create(
            trip=trip, user=user_to_add,
            defaults={'role': role}
        )
        
        if not created:
            collaborator.role = role
            collaborator.save()
            
        return Response({'status': 'Collaborator added/updated'})

class TripSectionViewSet(viewsets.ModelViewSet):
    queryset = TripSection.objects.all()
    serializer_class = TripSectionSerializer
    permission_classes = (permissions.IsAuthenticated,)

class TripActivityViewSet(viewsets.ModelViewSet):
    queryset = TripActivity.objects.all()
    serializer_class = TripActivitySerializer
    permission_classes = (permissions.IsAuthenticated,)
