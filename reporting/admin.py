from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'status', 'generated_by', 'created_at', 'completed_at')
    list_filter = ('report_type', 'status', 'created_at')
    search_fields = ('title', 'generated_by__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'completed_at')

    fieldsets = (
        ('Report Information', {
            'fields': ('report_type', 'title', 'description', 'status')
        }),
        ('Parameters', {
            'fields': ('start_date', 'end_date', 'parameters')
        }),
        ('File Information', {
            'fields': ('file_path', 'file_format')
        }),
        ('Metadata', {
            'fields': ('generated_by', 'created_at', 'completed_at', 'error_message')
        }),
    )
