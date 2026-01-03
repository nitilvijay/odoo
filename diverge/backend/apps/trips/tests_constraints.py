from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta, datetime
from apps.locations.models import City, Activity
from apps.trips.models import Trip, TripSection, TripActivity
from apps.trips.services import validate_trip, fork_trip, copy_trip

User = get_user_model()

class ConstraintTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.city = City.objects.create(name='Test City', country='Test Country', latitude=0, longitude=0, cost_index=5)
        self.activity_a = Activity.objects.create(
            city=self.city, name='Activity A', duration_minutes=60, estimated_cost=50, latitude=0, longitude=0
        )
        self.activity_b = Activity.objects.create(
            city=self.city, name='Activity B', duration_minutes=60, estimated_cost=50, latitude=0, longitude=0
        )
        
        today = timezone.now().date()
        self.trip = Trip.objects.create(
            title="Test Trip", owner=self.user, 
            start_date=today, end_date=today + timedelta(days=5), budget=500
        )
        self.section = TripSection.objects.create(trip=self.trip, city=self.city, start_date=today, end_date=today)

    def test_overlap_detection(self):
        now = timezone.now()
        # Activity A: 10:00 - 11:00
        start_a = now.replace(hour=10, minute=0, second=0, microsecond=0)
        end_a = start_a + timedelta(minutes=60)
        
        TripActivity.objects.create(
            section=self.section, activity=self.activity_a, start_time=start_a, end_time=end_a
        )
        
        # Activity B: 10:30 - 11:30 (Overlap!)
        start_b = start_a + timedelta(minutes=30)
        end_b = start_b + timedelta(minutes=60)
        
        TripActivity.objects.create(
            section=self.section, activity=self.activity_b, start_time=start_b, end_time=end_b
        )
        
        result = validate_trip(self.trip.id)
        self.assertFalse(result['ok'])
        self.assertTrue(any(v['type'] == 'overlap' for v in result['violations']))

    def test_budget_exceeded(self):
        TripActivity.objects.create(
            section=self.section,
            activity=self.activity_a,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(hours=1),
            cost_actual=600 # Budget is 500
        )
        
        result = validate_trip(self.trip.id)
        self.assertFalse(result['ok'])
        self.assertTrue(any(v['type'] == 'budget' for v in result['violations']))

    def test_daily_limit_exceeded(self):
        # 17 hours activity (exceeds 16)
        TripActivity.objects.create(
            section=self.section,
            activity=self.activity_a,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(hours=17)
        )
        
        result = validate_trip(self.trip.id)
        self.assertFalse(result['ok'])
        self.assertTrue(any(v['type'] == 'capacity' for v in result['violations']))

    def test_fork_trip(self):
        user2 = User.objects.create_user(username='user2', password='password')
        
        # Add data to trip
        TripActivity.objects.create(
            section=self.section,
            activity=self.activity_a,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(hours=1)
        )
        
        forked_trip = fork_trip(self.trip, user2)
        
        self.assertEqual(forked_trip.owner, user2)
        self.assertEqual(forked_trip.parent_trip, self.trip)
        self.assertEqual(forked_trip.sections.count(), 1)
        self.assertEqual(forked_trip.sections.first().activities.count(), 1)
        
        # Verify original popularity
        self.trip.refresh_from_db()
        self.assertEqual(self.trip.copy_count, 1)

    def test_copy_trip(self):
        user2 = User.objects.create_user(username='user2', password='password')
        
        copied_trip = copy_trip(self.trip, user2)
        
        self.assertEqual(copied_trip.owner, user2)
        self.assertIsNone(copied_trip.parent_trip)
        
        # Verify original popularity checks increment even for copy
        self.trip.refresh_from_db()
        self.assertEqual(self.trip.copy_count, 1)
