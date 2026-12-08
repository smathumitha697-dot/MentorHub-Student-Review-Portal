from django.test import TestCase
from django.contrib.auth.models import User, Group
from .models import Assignment, Submission, AuditLog

PW = 'pass12345'


class PortalTests(TestCase):
    def setUp(self):
        for g in ('Student', 'Mentor', 'Coordinator'):
            Group.objects.create(name=g)

        def mk(name, group):
            u = User.objects.create_user(name, password=PW)
            u.groups.add(Group.objects.get(name=group))
            return u

        self.s1 = mk('s1', 'Student')
        self.s2 = mk('s2', 'Student')
        self.m1 = mk('m1', 'Mentor')
        self.m2 = mk('m2', 'Mentor')
        self.c1 = mk('c1', 'Coordinator')
        Assignment.objects.create(student=self.s1, mentor=self.m1)
        Assignment.objects.create(student=self.s2, mentor=self.m2)
        self.sub1 = Submission.objects.create(
            student=self.s1, title='P1', link='https://a.com')
        self.sub2 = Submission.objects.create(
            student=self.s2, title='P2', link='https://b.com')

    def login(self, name):
        self.client.login(username=name, password=PW)

    def titles(self):
        return [i['title'] for i in self.client.get('/api/status/').json()['items']]

    # 1
    def test_anonymous_redirected_to_login(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code, 302)

    # 2
    def test_anonymous_cannot_use_api(self):
        r = self.client.get('/api/status/')
        self.assertEqual(r.status_code, 302)

    # 3
    def test_student_can_submit(self):
        self.login('s1')
        r = self.client.post('/submit/', {'title': 'New', 'link': 'https://x.com'})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Submission.objects.filter(title='New').exists())

    # 4
    def test_invalid_link_rejected(self):
        self.login('s1')
        self.client.post('/submit/', {'title': 'Bad', 'link': 'notalink'})
        self.assertFalse(Submission.objects.filter(title='Bad').exists())

    # 5
    def test_mentor_cannot_submit(self):
        self.login('m1')
        r = self.client.post('/submit/', {'title': 'X', 'link': 'https://x.com'})
        self.assertEqual(r.status_code, 403)

    # 6
    def test_student_cannot_review(self):
        self.login('s1')
        r = self.client.post(f'/review/{self.sub1.id}/', {'decision': 'APPROVED'})
        self.assertEqual(r.status_code, 403)

    # 7
    def test_assigned_mentor_can_approve(self):
        self.login('m1')
        self.client.post(f'/review/{self.sub1.id}/', {'decision': 'APPROVED'})
        self.sub1.refresh_from_db()
        self.assertEqual(self.sub1.status, 'APPROVED')

    # 8
    def test_other_mentor_gets_403(self):
        self.login('m2')
        r = self.client.post(f'/review/{self.sub1.id}/', {'decision': 'APPROVED'})
        self.assertEqual(r.status_code, 403)
        self.sub1.refresh_from_db()
        self.assertEqual(self.sub1.status, 'PENDING')

    # 9
    def test_other_mentor_cannot_open_review_page(self):
        self.login('m2')
        r = self.client.get(f'/review/{self.sub1.id}/')
        self.assertEqual(r.status_code, 403)

    # 10
    def test_reject_requires_comment(self):
        self.login('m1')
        r = self.client.post(f'/review/{self.sub1.id}/', {'decision': 'REJECTED'})
        self.assertEqual(r.status_code, 400)
        self.sub1.refresh_from_db()
        self.assertEqual(self.sub1.status, 'PENDING')

    # 11
    def test_duplicate_review_blocked(self):
        self.login('m1')
        self.client.post(f'/review/{self.sub1.id}/', {'decision': 'APPROVED'})
        r = self.client.post(f'/review/{self.sub1.id}/', {'decision': 'REJECTED', 'comment': 'x'})
        self.assertEqual(r.status_code, 409)
        self.sub1.refresh_from_db()
        self.assertEqual(self.sub1.status, 'APPROVED')

    # 12
    def test_audit_log_created_on_review(self):
        self.login('m1')
        self.client.post(f'/review/{self.sub1.id}/', {'decision': 'APPROVED'})
        log = AuditLog.objects.filter(submission=self.sub1, new_state='APPROVED').first()
        self.assertIsNotNone(log)
        self.assertEqual(log.actor, self.m1)
        self.assertEqual(log.old_state, 'PENDING')

    # 13
    def test_student_sees_only_own(self):
        self.login('s1')
        self.assertEqual(self.titles(), ['P1'])

    # 14
    def test_mentor_sees_only_assigned(self):
        self.login('m1')
        self.assertEqual(self.titles(), ['P1'])

    # 15
    def test_coordinator_sees_all(self):
        self.login('c1')
        self.assertEqual(sorted(self.titles()), ['P1', 'P2'])