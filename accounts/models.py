from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model with role-based access control
    Implements Maker-Checker workflow pattern
    """

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', _('Administrator')
        MAKER = 'MAKER', _('Maker')
        CHECKER = 'CHECKER', _('Checker')
        VIEWER = 'VIEWER', _('Viewer')

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER,
        help_text=_('User role for access control')
    )

    phone_number = models.CharField(max_length=15, blank=True, null=True)
    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def can_create_order(self):
        """Check if user can create orders (Maker role)"""
        return self.role in [self.Role.MAKER, self.Role.ADMIN]

    def can_approve_order(self):
        """Check if user can approve orders (Checker role)"""
        return self.role in [self.Role.CHECKER, self.Role.ADMIN]

    def can_view_reports(self):
        """Check if user can view reports"""
        return self.role in [self.Role.VIEWER, self.Role.CHECKER, self.Role.ADMIN]

    def is_admin_user(self):
        """Check if user is admin"""
        return self.role == self.Role.ADMIN


class AuditLog(models.Model):
    """
    Audit trail for tracking all user actions
    Implements audit pattern for compliance
    """

    class Action(models.TextChoices):
        CREATE = 'CREATE', _('Created')
        UPDATE = 'UPDATE', _('Updated')
        DELETE = 'DELETE', _('Deleted')
        APPROVE = 'APPROVE', _('Approved')
        REJECT = 'REJECT', _('Rejected')
        VIEW = 'VIEW', _('Viewed')

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=Action.choices)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['model_name', 'object_id']),
        ]

    def __str__(self):
        return f"{self.user} - {self.action} - {self.model_name} at {self.timestamp}"
