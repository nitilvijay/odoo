from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.locations.models import City, Activity

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds initial data for testing'

    def handle(self, *args, **options):
        # Create Admin
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write(self.style.SUCCESS('Created admin user'))

        # Create Cities
        cities_data = [
            {'name': 'Paris', 'country': 'France', 'lat': 48.8566, 'lon': 2.3522, 'cost': 8},
            {'name': 'Tokyo', 'country': 'Japan', 'lat': 35.6762, 'lon': 139.6503, 'cost': 9},
            {'name': 'New York', 'country': 'USA', 'lat': 40.7128, 'lon': -74.0060, 'cost': 10},
        ]

        for c in cities_data:
            city, created = City.objects.get_or_create(
                name=c['name'],
                defaults={
                    'country': c['country'],
                    'latitude': c['lat'],
                    'longitude': c['lon'],
                    'cost_index': c['cost']
                }
            )
            if created:
                self.stdout.write(f"Created city {city.name}")
                
                # Create default activities
                Activity.objects.create(
                    city=city,
                    name=f"City Tour {city.name}",
                    duration_minutes=120,
                    estimated_cost=50.00,
                    latitude=city.latitude,
                    longitude=city.longitude
                )

        self.stdout.write(self.style.SUCCESS('Seeding complete'))
