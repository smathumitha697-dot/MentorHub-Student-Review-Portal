from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('submit/', views.submit, name='submit'),
    path('review/<int:pk>/', views.review, name='review'),
    path('resubmit/<int:pk>/', views.resubmit, name='resubmit'),
    path('api/status/', views.api_status, name='api_status'),
]