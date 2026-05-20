from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'registration_number', 'center', 'current_course', 'phone')
    search_fields = ('name', 'registration_number', 'phone', 'email')
    list_filter = ('center', 'current_course')
    readonly_fields = ('admission_number', 'registration_number')
