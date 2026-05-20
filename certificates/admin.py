from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'certificate_number', 'issue_date', 'is_revoked')
    search_fields = ('student__name', 'certificate_number')
    list_filter = ('course', 'is_revoked')
    readonly_fields = ('certificate_number', 'verification_code')
