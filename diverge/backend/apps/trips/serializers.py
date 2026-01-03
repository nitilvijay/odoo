from rest_framework import serializers
from .models import Trip, TripSection, TripActivity, Collaborator
from apps.locations.serializers import CitySerializer, ActivitySerializer

class TripActivitySerializer(serializers.ModelSerializer):
    activity_details = ActivitySerializer(source='activity', read_only=True)

    class Meta:
        model = TripActivity
        fields = ('id', 'section', 'activity', 'activity_details', 'start_time', 'end_time', 'cost_actual', 'notes')

class TripSectionSerializer(serializers.ModelSerializer):
    city_details = CitySerializer(source='city', read_only=True)
    activities = TripActivitySerializer(many=True, read_only=True)

    class Meta:
        model = TripSection
        fields = ('id', 'trip', 'city', 'city_details', 'start_date', 'end_date', 'order', 'activities')

class CollaboratorSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Collaborator
        fields = ('id', 'user', 'username', 'role')

class TripSerializer(serializers.ModelSerializer):
    sections = TripSectionSerializer(many=True, read_only=True)
    collaborators = CollaboratorSerializer(many=True, read_only=True)
    owner_username = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Trip
        fields = ('id', 'title', 'description', 'owner', 'owner_username', 'start_date', 'end_date', 'budget', 'currency', 'created_at', 'updated_at', 'sections', 'collaborators', 'is_public', 'copy_count')
        read_only_fields = ('owner', 'created_at', 'updated_at', 'copy_count')

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['owner'] = user
        return super().create(validated_data)
