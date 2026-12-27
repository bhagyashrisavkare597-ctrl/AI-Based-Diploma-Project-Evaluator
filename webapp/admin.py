from django.contrib import admin
from webapp.models import user_profile
from webapp.models import ProjectSubmission
from webapp.models import Evaluation
from webapp.models import ContactMessage
from webapp.models import ProjectReport
# Register your models here.

admin.site.register(user_profile)

admin.site.register(ProjectSubmission)

admin.site.register(Evaluation)

admin.site.register(ContactMessage)

admin.site.register(ProjectReport)