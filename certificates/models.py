from django.db import models
from students.models import Student
from courses.models import Course
import uuid

class Certificate(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    certificate_number = models.CharField(max_length=100, unique=True, blank=True)
    issue_date = models.DateField(auto_now_add=True)
    verification_code = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_revoked = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.certificate_number:
            # Generate a certificate number like MJV/CERT/26/001
            year_str = self.issue_date.strftime('%y') if self.issue_date else 'XX'
            super().save(*args, **kwargs)
            self.certificate_number = f"MJV/CERT/{year_str}/{self.pk:05d}"
            super().save(update_fields=['certificate_number'])
        else:
            super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.name} - {self.course.get_name_display()} ({self.certificate_number})"
