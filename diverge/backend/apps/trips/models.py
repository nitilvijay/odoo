from django.db import models
from django.conf import settings
from apps.locations.models import City, Activity

class Trip(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_trips')
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Fork/Copy tracking
    parent_trip = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='forks')
    is_public = models.BooleanField(default=False)
    
    # Derived popularity metric
    copy_count = models.IntegerField(default=0)

    @property
    def status(self):
        from django.utils import timezone
        today = timezone.now().date()
        if today < self.start_date:
            return 'upcoming'
        elif self.start_date <= today <= self.end_date:
            return 'ongoing'
        else:
            return 'completed'

    def __str__(self):
        return self.title

class Collaborator(models.Model):
    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        EDITOR = 'editor', 'Editor'
        VIEWER = 'viewer', 'Viewer'

    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='collaborators')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='collaborations')
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VIEWER)

    class Meta:
        unique_together = ('trip', 'user')

class TripSection(models.Model):
    """
    Represents a stay in a city or a logical segment of the trip.
    """
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='sections')
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'start_date']

    def __str__(self):
        return f"{self.city.name} ({self.start_date} - {self.end_date})"

class TripActivity(models.Model):
    """
    A specific scheduled activity instance within a trip.
    """
    section = models.ForeignKey(TripSection, on_delete=models.CASCADE, related_name='activities')
    activity = models.ForeignKey(Activity, on_delete=models.PROTECT) # Don't delete history if definition changes? Or CASCADE? PROTECT is safer.
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    cost_actual = models.DecimalField(max_digits=10, decimal_places=2, help_text="Overridden cost for this trip", blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['start_time']

    def save(self, *args, **kwargs):
        if self.cost_actual is None:
            self.cost_actual = self.activity.estimated_cost
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.activity.name} at {self.start_time}"
