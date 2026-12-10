from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import Submission, Review, AuditLog, Assignment
from django.utils import timezone


def in_group(user, name):
    return user.groups.filter(name=name).exists()


def visible_submissions(user):
    if in_group(user, 'Student'):
        return Submission.objects.filter(student=user)
    if in_group(user, 'Mentor'):
        return Submission.objects.filter(student__assigned_mentor__mentor=user)
    if in_group(user, 'Coordinator') or user.is_superuser:
        return Submission.objects.all()
    raise PermissionDenied


@login_required
def dashboard(request):
    subs = visible_submissions(request.user).order_by('-updated_at')
    return render(request, 'portal/dashboard.html', {
        'subs': subs,
        'is_mentor': in_group(request.user, 'Mentor'),
        'is_student': in_group(request.user, 'Student'),
    })


@login_required
def submit(request):
    if not in_group(request.user, 'Student'):
        raise PermissionDenied
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        link = request.POST.get('link', '').strip()
        if not title or not link.startswith('http'):
            return render(request, 'portal/submit.html',
                          {'error': 'Valid title and http link venum'})
        version = Submission.objects.filter(
            student=request.user, title=title).count() + 1
        s = Submission.objects.create(
            student=request.user, title=title, link=link, version=version)
        AuditLog.objects.create(actor=request.user, submission=s,
                                old_state='NONE', new_state='PENDING')
        return redirect('dashboard')
    return render(request, 'portal/submit.html')


@login_required
def review(request, pk):
    if not in_group(request.user, 'Mentor'):
        raise PermissionDenied
    with transaction.atomic():
        sub = get_object_or_404(Submission.objects.select_for_update(), pk=pk)
        if not Assignment.objects.filter(
                student=sub.student, mentor=request.user).exists():
            raise PermissionDenied
        if request.method == 'POST':
            if sub.status != 'PENDING':
                return render(request, 'portal/review.html', {
                    'sub': sub, 'error': 'Already reviewed'}, status=409)
            decision = request.POST.get('decision')
            comment = request.POST.get('comment', '').strip()
            if decision not in ('APPROVED', 'REJECTED'):
                return render(request, 'portal/review.html', {
                    'sub': sub, 'error': 'Bad decision'}, status=400)
            if decision == 'REJECTED' and not comment:
                return render(request, 'portal/review.html', {
                    'sub': sub, 'error': 'Reject ku comment venum'}, status=400)
            old = sub.status
            sub.status = decision
            sub.save()
            Review.objects.create(submission=sub, mentor=request.user,
                                  decision=decision, comment=comment)
            AuditLog.objects.create(actor=request.user, submission=sub,
                                    old_state=old, new_state=decision)
            return redirect('dashboard')
    return render(request, 'portal/review.html', {'sub': sub})


@login_required
def api_status(request):
    subs = visible_submissions(request.user).order_by('-updated_at')
    data = []
    for s in subs:
        r = s.review_set.order_by('-created_at').first()
        data.append({
            'id': s.id, 'title': s.title, 'link': s.link,
            'version': s.version, 'status': s.status,
            'updated': timezone.localtime(s.updated_at).strftime('%d %b %H:%M:%S'),
            'comment': r.comment if r else '', 'note': s.note,
        })
    return JsonResponse({'items': data})
@login_required
def resubmit(request, pk):
    if not in_group(request.user, 'Student'):
        raise PermissionDenied
    old = get_object_or_404(Submission, pk=pk, student=request.user)
    if old.status != 'REJECTED':
        raise PermissionDenied
    if Submission.objects.filter(student=request.user, title=old.title,
                                 version__gt=old.version).exists():
        raise PermissionDenied
    comment = old.review_set.last()
    if request.method == 'POST':
        link = request.POST.get('link', '').strip()
        note = request.POST.get('note', '').strip()
        if not link.startswith('http') or not note:
            return render(request, 'portal/resubmit.html', {
                'old': old, 'comment': comment,
                'error': 'Valid link and note venum'})
        s = Submission.objects.create(
            student=request.user, title=old.title, link=link,
            note=note, version=old.version + 1)
        AuditLog.objects.create(actor=request.user, submission=s,
                                old_state='REJECTED', new_state='PENDING')
        return redirect('dashboard')
    return render(request, 'portal/resubmit.html',
                  {'old': old, 'comment': comment})