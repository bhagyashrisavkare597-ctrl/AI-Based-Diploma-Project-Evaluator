"""Final_Year URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from webapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home,name='home'),
    path('about/', views.about),
    path('contact/', views.contact,name='contact'),
    path('features/', views.features),
    path('how_it_works/', views.how_it_works),
    path('login/', views.login),
    path('registration/', views.registration, name='registration'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('upload_project/', views.upload_project, name='upload_project'),
    path('evaluate/', views.evaluate, name='evaluate'),
    path('dashboardmain/',views.dashboardmain,name='dashboardmain'),
    path('logout/',views.logout,name='logout'),
    path('Mainpage/',views.dashboard,name='Mainpage'),



    path(
         'report-error/',
          views.report_error,
          name='report_error'
    ),
    path(
        'ai-evaluate/<int:project_id>/',
        views.ai_evaluate_project,
        name='ai_evaluate_project'
    ),

    path(
        'evaluations/',
        views.evaluations,
        name='evaluations'
    ),

    # Reports page
    path(
        'reports/',
        views.reports,
        name='reports'
    ),

    path('feedback/', views.feedback,name='feedback'),
    path('history/', views.history,name='history'),

    # PDF Download
    path(
        'download_evaluation_report/<int:project_id>/',
        views.download_evaluation_report,
        name='download_evaluation_report'
    ),

    path(
        "delete-project/<int:project_id>/",
         views.delete_project,
         name="delete_project"
    ),
]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)