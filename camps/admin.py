from django.contrib import admin
from .models import Camp, CampRegistration

class CampRegistrationInline(admin.TabularInline):
    model = CampRegistration
    extra = 0

@admin.register(Camp)
class CampAdmin(admin.ModelAdmin):
    list_display = ('name', 'center', 'date')
    list_filter = ('center', 'date')
    search_fields = ('name',)
    inlines = [CampRegistrationInline]

@admin.register(CampRegistration)
class CampRegistrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'camp', 'phone', 'grade', 'is_attended')
    list_filter = ('camp', 'grade', 'is_attended')
    search_fields = ('name', 'phone', 'email')
