import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Job(models.Model):
    """
    Represents a job posting in the system.
    """
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField()
    location = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True, help_text="Designates whether the job is currently active and visible to applicants.")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class CVSubmission(models.Model):
    """
    Represents a CV submitted by an applicant for a specific job.
    """
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='submissions')
    applicant_name = models.CharField(max_length=150)
    applicant_email = models.EmailField()
    cv_file = models.FileField(upload_to='cvs/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"CV for {self.job.title} from {self.applicant_name}"

class ApplicationLink(models.Model):
    """
    Represents a temporary, single-use link for a detailed application.
    Can be linked to a specific job or be a general application link.
    """
    job = models.ForeignKey(Job, on_delete=models.CASCADE, null=True, blank=True, related_name='application_links')
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generated_links')
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        job_title = self.job.title if self.job else "General Application"
        return f"Link for {job_title} - Expires {self.expires_at.strftime('%Y-%m-%d %H:%M')}"

class DetailedApplication(models.Model):
    """
    Represents a detailed application submitted through a temporary link.
    """
    link = models.OneToOneField(ApplicationLink, on_delete=models.CASCADE, related_name='application_details')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)
    cover_letter = models.TextField()
    # Add any other fields you need for the detailed application
    # e.g., portfolio_url = models.URLField(blank=True)
    # e.g., years_of_experience = models.IntegerField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Detailed application from {self.full_name}"
