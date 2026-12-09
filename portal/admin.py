from django.contrib import admin
from .models import Assignment, Submission, Review, AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'actor', 'submission', 'old_state', 'new_state', 'result')
    list_filter = ('new_state',)
    ordering = ('-timestamp',)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'version', 'status', 'updated_at')


admin.site.register([Assignment, Review])