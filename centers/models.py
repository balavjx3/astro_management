from django.db import models
from django.conf import settings

class Center(models.Model):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, unique=True, help_text="e.g., TRP, CJB, MDU, CHE")
    district = models.CharField(max_length=100)
    address = models.TextField()
    contact_number = models.CharField(max_length=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

class RegistrarProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='registrar_profile')
    center = models.ForeignKey(Center, on_delete=models.SET_NULL, null=True, blank=True, related_name='registrars')
    teacher_name = models.CharField(max_length=255)
    place = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    degree = models.CharField(max_length=100, blank=True, null=True)
    experience = models.CharField(max_length=100, blank=True, null=True)
    current_workplace = models.CharField(max_length=255, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.teacher_name} - {self.center.code if self.center else 'No Center'}"
