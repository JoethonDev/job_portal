from django.urls import path
from . import views

urlpatterns = [
    # Applicant Facing URLs
    path('', views.JobListView.as_view(), name='job-list'),
    path('job/<int:pk>/', views.JobDetailView.as_view(), name='job-detail'),
    path('apply/<uuid:token>/', views.application_form_view, name='application-form'),

    # HR Facing URLs
    path('hr/dashboard/', views.hr_dashboard, name='hr-dashboard'),
    path('hr/job/new/', views.JobCreateView.as_view(), name='job-create'),
    path('hr/job/<int:pk>/update/', views.JobUpdateView.as_view(), name='job-update'),
    path('hr/job/<int:pk>/delete/', views.JobDeleteView.as_view(), name='job-delete'),
    path('hr/job/<int:pk>/toggle-status/', views.toggle_job_status, name='job-toggle-status'),
    path('hr/job/<int:job_pk>/submissions/', views.view_cv_submissions, name='view-cv-submissions'),
    path('hr/links/generate/', views.generate_application_link, name='generate-link'),
    path('hr/applications/', views.view_detailed_applications, name='view-detailed-applications'),
]
