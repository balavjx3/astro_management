from django.db import models
from django.conf import settings
from centers.models import Center
from courses.models import Course
from datetime import date

class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile', null=True, blank=True)
    admission_number = models.CharField(max_length=50, unique=True, blank=True)
    registration_number = models.CharField(max_length=50, unique=True, blank=True)
    
    name = models.CharField(max_length=255)
    father_name = models.CharField(max_length=255)
    address = models.TextField()
    center = models.ForeignKey(Center, on_delete=models.SET_NULL, null=True, related_name='students')
    current_course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, related_name='enrolled_students')
    
    dob = models.DateField()
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    education = models.CharField(max_length=255)
    work = models.CharField(max_length=255, blank=True, null=True)
    desire_message = models.TextField(blank=True, null=True)
    profile_photo = models.ImageField(upload_to='students/profiles/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.pk:
            super().save(*args, **kwargs) # Save first to get ID
            
            # Generate admission and registration numbers
            current_year = date.today().strftime('%y')
            current_month = date.today().strftime('%m')
            batch = f"{current_month}/{current_year}"
            seq = f"{self.pk:05d}"
            
            self.admission_number = f"MJV/REG/{batch}/{seq}"
            
            center_code = self.center.code if self.center else "XXX"
            self.registration_number = f"MJV/REG/{center_code}/{current_year}/{seq}"
            
            # We must save again to store these numbers
            super().save(update_fields=['admission_number', 'registration_number'])
        else:
            super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.registration_number})"
