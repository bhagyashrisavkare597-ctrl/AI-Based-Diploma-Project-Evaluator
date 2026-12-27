from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class user_profile(models.Model):
    student = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    Fullname=models.CharField(max_length=100)
    Email=models.EmailField()
    Mobile_No = models.IntegerField()
    Enrollnment_No = models.IntegerField()
    Collage_Name=models.CharField(max_length=50)
    Qualification=models.CharField(max_length=100)
    Branch=models.CharField(max_length=100)
    Semster=models.IntegerField()
    Skills=models.CharField(max_length=100)

    def __str__(self):
        return self.Fullname




class ProjectSubmission(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    Project_Title = models.CharField(max_length=200)
    Domain = models.CharField(max_length=100)
    Objectives = models.TextField()
    Technologies = models.CharField(max_length=300)

    Project_Description = models.TextField()

    Project_File = models.FileField(upload_to='projects/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.Project_Title


class Evaluation(models.Model):
    project=models.OneToOneField(ProjectSubmission,on_delete=models.CASCADE)

    Code_Quality=models.IntegerField(default=0)
    Functionality=models.IntegerField(default=0)
    Innovation = models.IntegerField(default=0)
    UI_UX = models.IntegerField(default=0)
    Project_Structure=models.IntegerField(default=0)
    Documentation=models.IntegerField(default=0)


    Total_Score=models.IntegerField(default=0)
    feedback=models.TextField(blank=True)

    evaluated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.project.Project_Title


class ContactMessage(models.Model):

    Name = models.CharField(max_length=100)
    Email = models.EmailField()
    Subject = models.CharField(max_length=200)
    Message = models.TextField()
    Created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.Name






class ProjectReport(models.Model):

    project = models.OneToOneField(
        'ProjectSubmission',
        on_delete=models.CASCADE,
        related_name='report'
    )

    abstract = models.TextField(blank=True)
    introduction = models.TextField(blank=True)
    problem_statement = models.TextField(blank=True)
    existing_system = models.TextField(blank=True)
    proposed_system = models.TextField(blank=True)
    methodology = models.TextField(blank=True)
    system_requirements = models.TextField(blank=True)
    modules = models.TextField(blank=True)
    advantages = models.TextField(blank=True)
    limitations = models.TextField(blank=True)
    future_scope = models.TextField(blank=True)
    conclusion = models.TextField(blank=True)
    references = models.TextField(blank=True)

    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.project.Project_Title
