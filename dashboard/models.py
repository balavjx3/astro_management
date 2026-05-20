from django.db import models
from django.conf import settings

class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username if self.user else 'All'}"

def create_notification(user, title, message):
    """
    Utility function to create a user-specific notification
    """
    try:
        return Notification.objects.create(user=user, title=title, message=message)
    except Exception as e:
        print(f"Error creating notification: {str(e)}")
        return None

def notify_super_admins(title, message):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    admins = User.objects.filter(role='SUPER_ADMIN')
    for admin in admins:
        create_notification(admin, title, message)

def notify_center_registrars(center, title, message):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    registrars = User.objects.filter(role='REGISTRAR', registrar_profile__center=center)
    for reg in registrars:
        create_notification(reg, title, message)

def notify_course_students(course, title, message):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    # Find students enrolled in the course that have an associated user account
    students = User.objects.filter(role='STUDENT', student_profile__current_course=course)
    for student in students:
        create_notification(student, title, message)

def notify_all_users(title, message):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    for user in User.objects.all():
        create_notification(user, title, message)
