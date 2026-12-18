# MentorHub - Student Review Portal

Django based role-based web app. Students submit project links, assigned mentors review them (approve or reject with a comment), and rejected work is resubmitted as a new version.

## Roles
- *Student*: submit, view own submissions, see mentor comment, resubmit rejected work
- *Mentor*: review only assigned students
- *Coordinator*: view all submissions

## Features
- Role based login (Django auth + Groups)
- Submission versions (v1, v2 ...)
- Approve / Reject (comment mandatory for reject)
- Live dashboard refresh every 5 seconds (polling, "Last updated" / "Disconnected" indicator)
- Audit log (actor, old state, new state, time)
- Server side permission checks (403 for unauthorized mentors)
- Duplicate and concurrent review protection (transaction + row lock)

## Tech
Python, Django, SQLite, HTML, JavaScript

## Setup

python -m venv venv
venv\Scripts\activate
pip install django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

Open http://127.0.0.1:8000/

## Initial data
In /admin/: create groups Student, Mentor, Coordinator, create users, add each user to a group, then create Assignments (student -> mentor).

## Demo accounts (synthetic data)
| User | Role |
|------|------|
| student1, student2 | Student |
| mentor1, mentor2 | Mentor |
| admin | Superuser |

mentor1 is assigned to student1, mentor2 to student2.

## Run tests

python manage.py test

15 authorization and workflow tests (all pass).

## Two browser demo
Use a normal window for the student and an Incognito window for the mentor. Approve in the mentor window and the student dashboard updates within 5 seconds.

## Project structure
- portal/models.py - Assignment, Submission, Review, AuditLog
- portal/views.py - dashboard, submit, review, resubmit, api_status
- portal/templates/ - HTML pages
- portal/tests.py - automated tests