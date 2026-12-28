from django.conf import settings
from django.db import models

# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(max_length=500, blank=True)
    pronouns = models.CharField(max_length=50, blank=True)
    image = models.ImageField(upload_to="profile_pictures/", blank=True)

    def __str__(self):
        return f"{self.user.username} Profile"