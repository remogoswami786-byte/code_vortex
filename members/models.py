from django.db import models

# Create your models here.
from django.contrib.auth.models import User

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=50, unique=True)
    semester = models.CharField(max_length=20, default='Semester 1')

    def __str__(self):
        return f"{self.user.username} ({self.roll_number})"