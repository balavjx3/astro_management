from django.contrib import admin
from .models import Center, RegistrarProfile

@admin.register(Center)
class CenterAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'district', 'is_active')
    search_fields = ('name', 'code', 'district')
    list_filter = ('is_active', 'district')

@admin.register(RegistrarProfile)
class RegistrarProfileAdmin(admin.ModelAdmin):
    list_display = ('teacher_name', 'user', 'center', 'contact_number')
    search_fields = ('teacher_name', 'user__username', 'contact_number')
    list_filter = ('center',)
