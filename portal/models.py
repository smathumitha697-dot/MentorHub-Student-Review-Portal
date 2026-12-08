from django.db import models
from django.contrib.auth.models import User

class Assignment(models.Model):
    student = models.OneToOneField(User, on_delete=models.CASCADE, related_name='assigned_mentor')
    mentor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentees')
    created_at = models.DateTimeField(auto_now_add=True)

class Submission(models.Model):
    STATUS = [('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')]
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    link = models.URLField()
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=STATUS, default='PENDING')
    updated_at = models.DateTimeField(auto_now=True)
    note = models.TextField(blank=True)


class Review(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE)
    mentor = models.ForeignKey(User, on_delete=models.CASCADE)
    decision = models.CharField(max_length=10)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class AuditLog(models.Model):
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE)
    old_state = models.CharField(max_length=10)
    new_state = models.CharField(max_length=10)
    result = models.CharField(max_length=20, default='ACCEPTED')
    timestamp = models.DateTimeField(auto_now_add=True)