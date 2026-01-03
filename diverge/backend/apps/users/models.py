from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class BudgetStyle(models.TextChoices):
        LOW = 'low', 'Low'
        MODERATE = 'moderate', 'Moderate'
        HIGH = 'high', 'High'

    class TravelPace(models.TextChoices):
        SLOW = 'slow', 'Slow'
        BALANCED = 'balanced', 'Balanced'
        FAST = 'fast', 'Fast'

    bio = models.TextField(blank=True)
    budget_style = models.CharField(
        max_length=20, 
        choices=BudgetStyle.choices, 
        default=BudgetStyle.MODERATE
    )
    travel_pace = models.CharField(
        max_length=20, 
        choices=TravelPace.choices, 
        default=TravelPace.BALANCED
    )
    interests = models.JSONField(default=list, blank=True, help_text="List of interests e.g. ['Museums', 'Food']")

    def __str__(self):
        return self.username
