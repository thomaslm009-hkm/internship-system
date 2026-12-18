from django.contrib import admin
from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'company_name', 'position', 'student', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status', 'start_date')
    search_fields = ('company_name', 'position', 'student__username')
