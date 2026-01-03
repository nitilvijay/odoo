from django.db import models

class City(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    cost_index = models.IntegerField(default=1, help_text="1-10 scale of expensiveness")
    
    # Store images as simple URLs or use a Media model. 
    # For now, let's keep it simple with a JSONField or separate model? 
    # Requirement said "Images stored via Media model".
    
    class Meta:
        verbose_name_plural = "Cities"
        ordering = ['country', 'name']

    def __str__(self):
        return f"{self.name}, {self.country}"

class Activity(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='activities')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duration_minutes = models.IntegerField(help_text="Expected duration in minutes")
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_buffer = models.BooleanField(default=False, help_text="If true, this is a buffer/free-time block")

    def __str__(self):
        return f"{self.name} ({self.city.name})"

class Media(models.Model):
    """
    To store images for Cities or Activities.
    """
    image = models.ImageField(upload_to='uploads/')
    city = models.ForeignKey(City, on_delete=models.CASCADE, null=True, blank=True, related_name='media')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, null=True, blank=True, related_name='media')
    caption = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"Image for {self.city or self.activity}"
