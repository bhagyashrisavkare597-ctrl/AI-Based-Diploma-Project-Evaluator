from django import forms
from .models import user_profile
from .models import ProjectSubmission

class rgis_form(forms.Form):
    Fullname=forms.CharField(max_length=50)
    Username=forms.CharField(max_length=50)
    Email=forms.EmailField()
    Password=forms.CharField(widget=forms.PasswordInput)

class Userprofileform(forms.ModelForm):
    class Meta:
        model=user_profile
        fields=[
            'Fullname',
            'Email',
            'Mobile_No',
            'Enrollnment_No',
            'Collage_Name',
            'Qualification',
            'Branch',
            'Semster',
            'Skills'
        ]

class uploadproform(forms.ModelForm):
    class Meta:
        model=ProjectSubmission
        fields=[
            'Project_Title',
            'Domain',
            'Objectives',
            'Technologies',
            'Project_Description',
            'Project_File'


        ]
