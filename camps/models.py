from django.db import models
from centers.models import Center

class Camp(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    center = models.ForeignKey(Center, on_delete=models.CASCADE, related_name='camps')
    date = models.DateField()
    
    def __str__(self):
        return f"{self.name} at {self.center.name} ({self.date})"

class CampRegistration(models.Model):
    GRADE_CHOICES = (
        ('BASIC', 'Basic'),
        ('ADVANCE', 'Advance'),
    )
    
    camp = models.ForeignKey(Camp, on_delete=models.CASCADE, related_name='registrations')
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15)
    grade = models.CharField(max_length=20, choices=GRADE_CHOICES)
    is_attended = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.camp.name}"
