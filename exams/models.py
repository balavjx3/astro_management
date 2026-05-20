from django.db import models
from courses.models import Course
from students.models import Student

class ExamSubject(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100, help_text="e.g. BLA1, BLA3 Workbook")
    max_marks = models.IntegerField()
    passing_marks = models.IntegerField()
    
    def __str__(self):
        return f"{self.course.get_name_display()} - {self.name}"

class ExamResult(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exam_results')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    exam_date = models.DateField()
    is_passed = models.BooleanField(default=False)
    total_marks_obtained = models.IntegerField(default=0)
    grade = models.CharField(max_length=10, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_result(self):
        subject_marks = self.subject_marks.all()
        total = 0
        passed_all = True
        for sm in subject_marks:
            total += sm.marks_obtained
            if sm.marks_obtained < sm.subject.passing_marks:
                passed_all = False
                
        self.total_marks_obtained = total
        self.is_passed = passed_all
        
        # Calculate Grade
        if not passed_all:
            self.grade = 'Fail'
        else:
            # simple grade logic, can be refined
            percent = (total / sum([sm.subject.max_marks for sm in subject_marks])) * 100 if subject_marks else 0
            if percent >= 90:
                self.grade = 'S'
            elif percent >= 80:
                self.grade = 'A'
            elif percent >= 70:
                self.grade = 'B'
            elif percent >= 60:
                self.grade = 'C'
            elif percent >= 50:
                self.grade = 'D'
            else:
                self.grade = 'E'
        self.save()

    def __str__(self):
        return f"{self.student.name} - {self.course.get_name_display()} Result"

class SubjectMark(models.Model):
    exam_result = models.ForeignKey(ExamResult, on_delete=models.CASCADE, related_name='subject_marks')
    subject = models.ForeignKey(ExamSubject, on_delete=models.CASCADE)
    marks_obtained = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.subject.name}: {self.marks_obtained}"
