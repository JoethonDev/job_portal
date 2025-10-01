from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Job, CVSubmission, ApplicationLink, DetailedApplication
from .forms import CVSubmissionForm, DetailedApplicationForm, JobForm, ApplicationLinkForm
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages

# Helper function to check if a user is HR (staff)
def is_hr_user(user):
    return user.is_authenticated and user.is_staff

class HRRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin to ensure user is logged in and is an HR staff member."""
    def test_func(self):
        return is_hr_user(self.request.user)

# --- Applicant Views ---

class JobListView(ListView):
    """Displays a list of all active jobs for applicants."""
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    
    def get_queryset(self):
        return Job.objects.filter(is_active=True).order_by('-created_at')

class JobDetailView(DetailView):
    """Displays details for a single job and handles CV submission."""
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CVSubmissionForm()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CVSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.job = self.object
            submission.save()
            messages.success(request, 'Your application has been submitted successfully!')
            return redirect('job-detail', pk=self.object.pk) # Or a success page
        
        context = self.get_context_data()
        context['form'] = form
        return self.render_to_response(context)

def application_form_view(request, token):
    """Handles the detailed application form submitted via a temporary link."""
    try:
        # Get the link but don't check for is_active yet
        link = ApplicationLink.objects.get(token=token)
    except ApplicationLink.DoesNotExist:
        # This covers invalid tokens
        return render(request, 'jobs/link_invalid.html')

    # --- NEW LOGIC ---
    # First, check if the link has expired
    if timezone.now() > link.expires_at:
        # If expired, render the expired page. No need to check is_active.
        return render(request, 'jobs/link_expired.html', {'link': link})

    # Second, check if the link has already been used (is_active is False)
    if link.is_used:
        # This covers links that have been successfully used once
        return render(request, 'jobs/link_invalid.html', {'message': 'This application link has already been used.'})
    # --- END NEW LOGIC ---

    if request.method == 'POST':
        form = DetailedApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.link = link
            application.save()
            
            # Deactivate the link after successful submission
            link.is_used = True
            link.save()
            
            return render(request, 'jobs/application_success.html')
    else:
        form = DetailedApplicationForm()

    return render(request, 'jobs/application_form.html', {
        'form': form,
        'job': link.job
    })


# --- HR Views ---

@login_required
@user_passes_test(is_hr_user)
def hr_dashboard(request):
    """Dashboard for HR, showing job stats and links to management pages."""
    jobs = Job.objects.filter(created_by=request.user).order_by('-created_at')
    recent_submissions = CVSubmission.objects.filter(job__in=jobs).order_by('-submitted_at')[:10]
    recent_applications = DetailedApplication.objects.filter(link__created_by=request.user).order_by('-submitted_at')[:10]
    
    context = {
        'jobs': jobs,
        'recent_submissions': recent_submissions,
        'recent_applications': recent_applications
    }
    return render(request, 'jobs/hr_dashboard.html', context)


class JobCreateView(HRRequiredMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('hr-dashboard')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class JobUpdateView(HRRequiredMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('hr-dashboard')

    def get_queryset(self):
        return Job.objects.filter(created_by=self.request.user)

class JobDeleteView(HRRequiredMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('hr-dashboard')
    
    def get_queryset(self):
        return Job.objects.filter(created_by=self.request.user)

@login_required
@user_passes_test(is_hr_user)
def toggle_job_status(request, pk):
    """Toggles the is_active status of a job."""
    job = get_object_or_404(Job, pk=pk, created_by=request.user)
    job.is_active = not job.is_active
    job.save()
    return redirect('hr-dashboard')

@login_required
@user_passes_test(is_hr_user)
def view_cv_submissions(request, job_pk):
    """Displays all CV submissions for a specific job."""
    job = get_object_or_404(Job, pk=job_pk, created_by=request.user)
    submissions = job.submissions.all().order_by('-submitted_at')
    return render(request, 'jobs/cv_list.html', {'job': job, 'submissions': submissions})

@login_required
@user_passes_test(is_hr_user)
def generate_application_link(request):
    """Generates a temporary link for a detailed application."""
    if request.method == 'POST':
        form = ApplicationLinkForm(request.POST)
        form.fields['job'].queryset = Job.objects.filter(created_by=request.user)
        if form.is_valid():
            link = form.save(commit=False)
            link.created_by = request.user
            link.expires_at = timezone.now() + timedelta(days=form.cleaned_data.get('duration_days', 7))
            link.save()
            full_link = request.build_absolute_uri(reverse('application-form', args=[str(link.token)]))
            return render(request, 'jobs/link_generated.html', {'link': full_link})
    else:
        form = ApplicationLinkForm()
        form.fields['job'].queryset = Job.objects.filter(created_by=request.user)
        
    return render(request, 'jobs/generate_link_form.html', {'form': form})
    
@login_required
@user_passes_test(is_hr_user)
def view_detailed_applications(request):
    """Lists all detailed applications received from generated links."""
    applications = DetailedApplication.objects.filter(link__created_by=request.user).order_by('-submitted_at')
    return render(request, 'jobs/detailed_application_list.html', {'applications': applications})
