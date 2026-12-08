from django.contrib import admin
from .models import Assignment, Submission, Review, AuditLog
admin.site.register([Assignment, Submission, Review, AuditLog])