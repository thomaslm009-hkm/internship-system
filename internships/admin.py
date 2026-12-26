from django.contrib import admin
from .models import StudentProfile, InternshipRequest


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'student_id', 'user', 'gpa', 'major')
    search_fields = ('student_id', 'user__username', 'user__first_name', 'user__last_name', 'major')


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'company_name', 'position', 'student', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status', 'start_date')
    search_fields = ('company_name', 'position', 'student__student_id', 'student__user__username')
