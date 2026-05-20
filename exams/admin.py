from django.contrib import admin
from .models import ExamSubject, ExamResult, SubjectMark

class SubjectMarkInline(admin.TabularInline):
    model = SubjectMark
    extra = 0

@admin.register(ExamSubject)
class ExamSubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'max_marks', 'passing_marks')
    list_filter = ('course',)

@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'exam_date', 'is_passed', 'total_marks_obtained', 'grade')
    list_filter = ('course', 'is_passed', 'exam_date')
    search_fields = ('student__name', 'student__registration_number')
    inlines = [SubjectMarkInline]
    
    actions = ['recalculate_results']
    
    @admin.action(description='Recalculate selected results')
    def recalculate_results(self, request, queryset):
        for result in queryset:
            result.calculate_result()
        self.message_user(request, "Recalculated successfully.")
