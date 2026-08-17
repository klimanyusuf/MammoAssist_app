from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('patient', 'Patient'),
        ('radiologist', 'Radiologist'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient')
    phone = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"

class ScreeningHistory(models.Model):
    RESULT_CHOICES = (
        ('pending', 'Pending'),
        ('benign', 'Benign'),
        ('malignant', 'Malignant'),
        ('inconclusive', 'Inconclusive'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='screenings')
    image_path = models.CharField(max_length=500)
    ai_finding = models.CharField(max_length=100, blank=True, null=True)
    ai_confidence = models.FloatField(blank=True, null=True)
    birads_category = models.CharField(max_length=10, blank=True, null=True)
    final_result = models.CharField(max_length=20, choices=RESULT_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_screenings')
    reviewed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Screening for {self.user.username} - {self.created_at.date()}"