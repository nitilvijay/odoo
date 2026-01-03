from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.trips.models import Trip
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')

    def test_user_creation(self):
        self.assertEqual(self.user.username, 'testuser')
        self.assertTrue(self.user.check_password('password'))

    def test_trip_status_upcoming(self):
        today = timezone.now().date()
        trip = Trip.objects.create(
            title="Future Trip",
            owner=self.user,
            start_date=today + timedelta(days=10),
            end_date=today + timedelta(days=15),
            budget=1000
        )
        self.assertEqual(trip.status, 'upcoming')

    def test_trip_status_ongoing(self):
        today = timezone.now().date()
        trip = Trip.objects.create(
            title="Current Trip",
            owner=self.user,
            start_date=today - timedelta(days=1),
            end_date=today + timedelta(days=1),
            budget=1000
        )
        self.assertEqual(trip.status, 'ongoing')

    def test_trip_status_completed(self):
        today = timezone.now().date()
        trip = Trip.objects.create(
            title="Past Trip",
            owner=self.user,
            start_date=today - timedelta(days=10),
            end_date=today - timedelta(days=5),
            budget=1000
        )
        self.assertEqual(trip.status, 'completed')
