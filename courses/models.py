from django.db import models

class Course(models.Model):
    LEVEL_CHOICES = (
        ('BASIC', 'Basic Level'),
        ('ADVANCED', 'Advanced Level'),
        ('MASTER', 'Master Level'),
        ('RESEARCH', 'Research Level'),
    )

    name = models.CharField(max_length=100, choices=LEVEL_CHOICES, unique=True)
    duration_months = models.IntegerField(help_text="Duration in months")
    award_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.get_name_display()
