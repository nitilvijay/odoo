from rest_framework import serializers
from .models import City, Activity, Media

class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = ('id', 'image', 'caption')

class ActivitySerializer(serializers.ModelSerializer):
    media = MediaSerializer(many=True, read_only=True)

    class Meta:
        model = Activity
        fields = '__all__'

class CitySerializer(serializers.ModelSerializer):
    media = MediaSerializer(many=True, read_only=True)
    activities = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = City
        fields = '__all__'
