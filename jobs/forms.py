from django import forms
from .models import Job, CVSubmission, DetailedApplication, ApplicationLink

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'requirements', 'location', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class CVSubmissionForm(forms.ModelForm):
    class Meta:
        model = CVSubmission
        fields = ['applicant_name', 'applicant_email', 'cv_file']
        widgets = {
            'applicant_name': forms.TextInput(attrs={'class': 'form-control'}),
            'applicant_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'cv_file': forms.FileInput(attrs={'class': 'form-control'}),
        }

class DetailedApplicationForm(forms.ModelForm):
    class Meta:
        model = DetailedApplication
        fields = ['full_name', 'email', 'phone_number', 'cover_letter']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'cover_letter': forms.Textarea(attrs={'class': 'form-control', 'rows': 7}),
        }

class ApplicationLinkForm(forms.ModelForm):
    duration_days = forms.IntegerField(
        min_value=1, 
        initial=7, 
        label="Link Duration (Days)",
        help_text="How many days until this link expires?",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = ApplicationLink
        fields = ['job']
        widgets = {
            'job': forms.Select(attrs={'class': 'form-select'}),
        }
        help_texts = {
            'job': 'Select a job for this application link, or leave blank for a general application.'
        }
