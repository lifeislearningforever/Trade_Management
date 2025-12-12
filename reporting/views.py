from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import Report


@login_required
def report_list(request):
    """List all reports"""
    if not request.user.can_view_reports():
        raise PermissionDenied("You don't have permission to view reports")

    reports = Report.objects.filter(generated_by=request.user).order_by('-created_at')
    return render(request, 'reporting/report_list.html', {'reports': reports})
