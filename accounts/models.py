from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('SUPER_ADMIN', 'Super Admin'),
        ('REGISTRAR', 'Vidyathipathi / Registrar'),
        ('STUDENT', 'Student'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STUDENT')
    phone = models.CharField(max_length=15, blank=True, null=True)
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
    
    @property
    def is_super_admin(self):
        return self.role == 'SUPER_ADMIN' or self.is_superuser
    
    @property
    def is_registrar(self):
        return self.role == 'REGISTRAR'
    
    @property
    def is_student(self):
        return self.role == 'STUDENT'
