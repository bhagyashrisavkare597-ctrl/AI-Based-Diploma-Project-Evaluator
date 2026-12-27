from django.shortcuts import render,get_object_or_404,redirect
from django.shortcuts import render, get_object_or_404
from webapp import forms
from django.db.models import Avg, Max
from .models import ProjectSubmission,Evaluation,ContactMessage,  user_profile,ProjectReport
from django.contrib.auth import authenticate, login as auth_login
from django.http import HttpResponseRedirect
from django.contrib.auth.models import User

from reportlab.lib.pagesizes import A4
from django.http import HttpResponse
from reportlab.lib import colors
import re
from xml.sax.saxutils import escape

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,

)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from openai import OpenAI
import os


# Create your views here.
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


def home(request):
    return render(request,'Myapp/home.html')



def login(request):
    if request.method=="POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect("/Mainpage")

        else:
            return render(request, 'Myapp/login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'Myapp/login.html')


def registration(request):
    if request.method=="POST":
        form=forms.rgis_form(request.POST)
        if form.is_valid():
            fullname=form.cleaned_data['Fullname']
            username=form.cleaned_data['Username']
            email=form.cleaned_data['Email']
            password=form.cleaned_data['Password']

            if User.objects.filter(username=username).exists():
                form.add_error('Username', 'Username already exists')

            else:
                User.objects.create_user(
                   first_name=fullname,
                   username=username,
                   email=email,
                   password=password
               )

            return HttpResponseRedirect("/dashboard")

    else:
        form=forms.rgis_form()
    return render(request,'Myapp/registration.html',{'form':form})


def about(request):
    return render(request,'Myapp/about.html')

def contact(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        ContactMessage.objects.create(
            Name=name,
            Email=email,
            Subject=subject,
            Message=message
        )

        return redirect('/')

    return render(request, 'Myapp/contact.html')

def features(request):
    return render(request,'Myapp/features.html')

def how_it_works(request):
    return render(request,'Myapp/how it works.html')

def dashboardmain(request):
    return render(request,'Myapp/dashboardmain.html')



def dashboard(request):

    # Current logged-in student ke projects
    user_projects = ProjectSubmission.objects.filter(
        student=request.user
    )

    # -----------------------------
    # 1. Projects Uploaded
    # -----------------------------

    total_projects = user_projects.count()


    # -----------------------------
    # 2. Projects Evaluated
    # -----------------------------

    evaluated_projects = Evaluation.objects.filter(
        project__student=request.user
    ).count()


    # -----------------------------
    # 3. Average Score
    # -----------------------------

    average_score = Evaluation.objects.filter(
        project__student=request.user
    ).aggregate(
        average=Avg('Total_Score')
    )['average'] or 0


    # -----------------------------
    # 4. Highest Score
    # -----------------------------

    highest_score = Evaluation.objects.filter(
        project__student=request.user
    ).aggregate(
        highest=Max('Total_Score')
    )['highest'] or 0


    context = {

        'total_projects': total_projects,

        'evaluated_projects': evaluated_projects,

        'average_score': round(average_score, 2),

        'highest_score': highest_score,

    }


    return render(
        request,
        'Myapp/Mainpage.html',
        context
    )



def Mainpage(request):

    project = ProjectSubmission.objects.filter(
        student=request.user
    ).order_by('-id').first()

    return render(
        request,
        'Myapp/Mainpage.html',
        {
            'project': project
        }
    )



def profile(request):
    if request.method=="POST":
        form=forms.Userprofileform(request.POST)

        if form.is_valid():
            profile=form.save(commit=False)
            profile.student=request.user
            profile.save()
            return HttpResponseRedirect('/dashboard')

    else:
        form=forms.Userprofileform()
    return render(request,'Myapp/profile.html',{'form':form})

def upload_project(request):
    if request.method == 'POST':
        form = forms.uploadproform(request.POST, request.FILES)

        if form.is_valid():
            project = form.save(commit=False)
            project.student = request.user
            project.save()

            print("PROJECT SAVED:", project)
            return HttpResponseRedirect('/evaluate')

        else:
            print("FORM ERRORS:", form.errors)

    else:
        form = forms.uploadproform()

    return render(request, 'Myapp/upload_project.html', {'form': form})

def evaluate(request):
    projects=ProjectSubmission.objects.all()

    return render(request,'Myapp/evaluate.html',{'projects':projects})



def evaluations(request):
    projects=ProjectSubmission.objects.filter(student=request.user)
    return render(request,'Myapp/evaluations.html',{'projects':projects})

def feedback(request):
    evaluations = Evaluation.objects.all().order_by('-id')

    return render(
        request,
        'Myapp/feedback.html',
        {'evaluations': evaluations}
    )

def logout(request):
    return render(request,'Myapp/login.html')



def history(request):

    evaluations = Evaluation.objects.select_related(
        "project"
    ).order_by("-evaluated_at")

    return render(
        request,
        "Myapp/history.html",
        {
            "evaluations": evaluations
        }
    )


def reports(request):
    projects = ProjectSubmission.objects.all()

    return render(
        request,
        "Myapp/reports.html",
        {
            "projects": projects
        }
    )



def report_error(request):
    return render(
        request,
        'Myapp/report_error.html'
    )







def delete_project(request, project_id):
    project = get_object_or_404(ProjectSubmission, id=project_id)

    if request.method == "POST":

        # Uploaded file ko storage se delete karo
        if project.Project_File:
            project.Project_File.delete(save=False)

        # Project delete hoga
        # Evaluation bhi CASCADE ki wajah se delete hogi
        project.delete()

        return redirect("evaluate")

    return redirect("evaluate")


def ai_evaluate_project(request, project_id):

    project = get_object_or_404(
        ProjectSubmission,
        id=project_id
    )

    evaluation = Evaluation.objects.filter(
        project=project
    ).first()

    if request.method == "POST":

        # ==========================================
        # PROJECT DATA
        # ==========================================

        title = (project.Project_Title or "").strip()
        domain = (project.Domain or "").strip()
        objectives = (project.Objectives or "").strip()
        technologies = (project.Technologies or "").strip()
        description = (project.Project_Description or "").strip()

        text = (
            title + " " +
            domain + " " +
            objectives + " " +
            technologies + " " +
            description
        ).lower()

        # ==========================================
        # 1. CODE QUALITY / 25
        # ==========================================

        code_quality = 5

        tech_list = [
            "python",
            "django",
            "flask",
            "java",
            "c++",
            "javascript",
            "html",
            "css",
            "bootstrap",
            "sql",
            "mysql",
            "sqlite",
            "mongodb",
            "machine learning",
            "artificial intelligence",
            "tensorflow",
            "pandas",
            "numpy"
        ]

        tech_count = sum(
            1 for tech in tech_list
            if tech in text
        )

        code_quality += min(tech_count * 2, 10)

        # Detailed description
        if len(description) > 100:
            code_quality += 2

        if len(description) > 250:
            code_quality += 2

        if len(description) > 500:
            code_quality += 2

        # Database / API / Security
        if (
            "database" in text
            or "mysql" in text
            or "sqlite" in text
            or "mongodb" in text
        ):
            code_quality += 1

        if "api" in text:
            code_quality += 1

        if (
            "authentication" in text
            or "security" in text
        ):
            code_quality += 1

        code_quality = min(code_quality, 25)

        # ==========================================
        # 2. FUNCTIONALITY / 25
        # ==========================================

        functionality = 5

        features = [
            "login",
            "registration",
            "dashboard",
            "profile",
            "search",
            "upload",
            "download",
            "admin",
            "authentication",
            "recommendation",
            "prediction",
            "evaluation",
            "feedback",
            "notification",
            "report",
            "filter",
            "application",
            "booking",
            "payment",
            "chat",
            "crud",
            "delete",
            "update"
        ]

        feature_count = sum(
            1 for feature in features
            if feature in text
        )

        functionality += min(
            feature_count * 2,
            14
        )

        if len(objectives) > 100:
            functionality += 2

        if len(objectives) > 250:
            functionality += 2

        if len(description) > 300:
            functionality += 2

        functionality = min(functionality, 25)

        # ==========================================
        # 3. INNOVATION / 20
        # ==========================================

        innovation = 5

        innovation_keywords = [
            "artificial intelligence",
            "machine learning",
            "deep learning",
            "ai",
            "automation",
            "prediction",
            "recommendation",
            "smart",
            "innovative",
            "innovation",
            "optimization",
            "personalized",
            "real time",
            "intelligent",
            "chatbot",
            "computer vision",
            "natural language processing",
            "nlp",
            "iot",
            "blockchain"
        ]

        innovation_count = sum(
            1 for word in innovation_keywords
            if word in text
        )

        innovation += min(
            innovation_count * 2,
            10
        )

        if len(objectives) > 150:
            innovation += 2

        if len(description) > 300:
            innovation += 2

        innovation = min(innovation, 20)

        # ==========================================
        # 4. UI / UX / 15
        # ==========================================

        ui_ux = 5

        ui_keywords = [
            "user interface",
            "user experience",
            "ui",
            "ux",
            "responsive",
            "mobile friendly",
            "bootstrap",
            "design",
            "navigation",
            "dashboard",
            "user friendly",
            "accessibility",
            "frontend",
            "web design",
            "interface",
            "layout",
            "css"
        ]

        ui_count = sum(
            1 for word in ui_keywords
            if word in text
        )

        ui_ux += min(
            ui_count * 2,
            8
        )

        if (
            "responsive" in text
            or "mobile friendly" in text
        ):
            ui_ux += 1

        if "user friendly" in text:
            ui_ux += 1

        ui_ux = min(ui_ux, 15)

        # ==========================================
        # 5. DOCUMENTATION / 15
        # ==========================================

        documentation = 3

        # Objectives
        if len(objectives) > 50:
            documentation += 2

        if len(objectives) > 150:
            documentation += 2

        if len(objectives) > 300:
            documentation += 2

        # Description
        if len(description) > 100:
            documentation += 2

        if len(description) > 250:
            documentation += 2

        # Domain
        if len(domain) > 5:
            documentation += 1

        # Technologies
        if len(technologies) > 10:
            documentation += 1

        if len(technologies) > 30:
            documentation += 1

        documentation = min(documentation, 15)

        # ==========================================
        # TOTAL SCORE / 100
        # ==========================================

        total_score = (
            code_quality +
            functionality +
            innovation +
            ui_ux +
            documentation
        )

        # Safety limit
        total_score = min(total_score, 100)

        # ==========================================
        # FEEDBACK
        # ==========================================

        feedback_parts = []

        # ------------------------------------------
        # Code Quality Feedback
        # ------------------------------------------

        if code_quality >= 20:

            feedback_parts.append(
                "Code Quality: Code is well organized "
                "and technically implemented."
            )

        elif code_quality >= 14:

            feedback_parts.append(
                "Code Quality: Code implementation is "
                "satisfactory but needs some improvement."
            )

        else:

            feedback_parts.append(
                "Code Quality: Code organization and "
                "implementation need significant improvement."
            )

        # ------------------------------------------
        # Functionality Feedback
        # ------------------------------------------

        if functionality >= 20:

            feedback_parts.append(
                "Functionality: The implemented features "
                "effectively achieve the project's main objective."
            )

        elif functionality >= 14:

            feedback_parts.append(
                "Functionality: The main functionality is "
                "implemented, but some additional features are required."
            )

        else:

            feedback_parts.append(
                "Functionality: Important project functionality "
                "is still missing."
            )

        # ------------------------------------------
        # Innovation Feedback
        # ------------------------------------------

        if innovation >= 16:

            feedback_parts.append(
                "Innovation: The project demonstrates "
                "good use of innovative concepts and technologies."
            )

        elif innovation >= 10:

            feedback_parts.append(
                "Innovation: The project has some innovative "
                "elements, but the uniqueness can be improved."
            )

        else:

            feedback_parts.append(
                "Innovation: Add more innovative features, "
                "automation, AI, or unique problem-solving approaches."
            )

        # ------------------------------------------
        # UI/UX Feedback
        # ------------------------------------------

        if ui_ux >= 12:

            feedback_parts.append(
                "UI/UX: The project provides a good user "
                "interface and user experience."
            )

        elif ui_ux >= 8:

            feedback_parts.append(
                "UI/UX: The interface is acceptable, but "
                "navigation, responsiveness and visual design can be improved."
            )

        else:

            feedback_parts.append(
                "UI/UX: Improve the interface, navigation, "
                "responsiveness and overall user experience."
            )

        # ------------------------------------------
        # Documentation Feedback
        # ------------------------------------------

        if documentation >= 12:

            feedback_parts.append(
                "Documentation: Project documentation clearly "
                "explains the objective and implementation."
            )

        elif documentation >= 8:

            feedback_parts.append(
                "Documentation: Documentation is available but "
                "more implementation details should be added."
            )

        else:

            feedback_parts.append(
                "Documentation: Add detailed objectives, "
                "methodology, implementation, testing and results."
            )

        # ------------------------------------------
        # General Improvements
        # ------------------------------------------

        feedback_parts.append(
            f"Improvement: Add more features directly related "
            f"to the main objective of {title}."
        )

        feedback_parts.append(
            f"Improvement: Optimize the {domain} implementation "
            f"and make better use of {technologies}."
        )

        feedback_parts.append(
            "Improvement: Add proper testing, error handling "
            "and validation."
        )

        feedback_parts.append(
            "Improvement: Improve the user interface and "
            "overall user experience."
        )

        # Final feedback
        feedback = "\n".join(feedback_parts)

        # ==========================================
        # SAVE EVALUATION
        # ==========================================

        evaluation, created = Evaluation.objects.update_or_create(
            project=project,

            defaults={
                "Code_Quality": code_quality,
                "Functionality": functionality,
                "Innovation": innovation,
                "UI_UX": ui_ux,
                "Documentation": documentation,
                "Total_Score": total_score,
                "feedback": feedback
            }
        )

    # ==========================================
    # RENDER PAGE
    # ==========================================

    return render(
        request,
        "Myapp/ai_evaluate_project.html",
        {
            "project": project,
            "evaluation": evaluation
        }
    )



def download_evaluation_report(request, project_id):

    # ==========================================
    # GET PROJECT
    # ==========================================

    project = get_object_or_404(
        ProjectSubmission,
        id=project_id,
        student=request.user
    )

    # ==========================================
    # GET EVALUATION
    # ==========================================

    evaluation = get_object_or_404(
        Evaluation,
        project=project
    )

    # ==========================================
    # PDF RESPONSE
    # ==========================================

    response = HttpResponse(
        content_type="application/pdf"
    )

    # Safe filename
    safe_title = re.sub(
        r'[^a-zA-Z0-9_-]',
        '_',
        str(project.Project_Title or "Project")
    )

    filename = f"{safe_title}_Evaluation_Report.pdf"

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    # ==========================================
    # PDF DOCUMENT
    # ==========================================

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=45,
        bottomMargin=45
    )

    # ==========================================
    # STYLES
    # ==========================================

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    section_style = ParagraphStyle(
        "SectionStyle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        spaceBefore=15,
        spaceAfter=10,
        textColor=colors.HexColor("#1E293B")
    )

    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        spaceAfter=6
    )

    feedback_style = ParagraphStyle(
        "FeedbackStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        leftIndent=8,
        spaceAfter=7
    )

    total_style = ParagraphStyle(
        "TotalStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=23,
        alignment=TA_CENTER
    )

    # ==========================================
    # STORY
    # ==========================================

    story = []

    # ==========================================
    # TITLE
    # ==========================================

    story.append(
        Paragraph(
            "PROJECT EVALUATION REPORT",
            title_style
        )
    )

    story.append(
        Spacer(1, 8)
    )

    # ==========================================
    # PROJECT DETAILS
    # ==========================================

    story.append(
        Paragraph(
            "Project Details",
            section_style
        )
    )

    project_details = [
        [
            Paragraph("<b>Project Title</b>", normal_style),
            Paragraph(
                escape(str(project.Project_Title or "-")),
                normal_style
            )
        ],
        [
            Paragraph("<b>Domain</b>", normal_style),
            Paragraph(
                escape(str(project.Domain or "-")),
                normal_style
            )
        ],
        [
            Paragraph("<b>Technologies</b>", normal_style),
            Paragraph(
                escape(str(project.Technologies or "-")),
                normal_style
            )
        ],
    ]

    project_table = Table(
        project_details,
        colWidths=[125, 365]
    )

    project_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#E8EEF9")
            ),
            (
                "BOX",
                (0, 0),
                (-1, -1),
                0.8,
                colors.HexColor("#B8C2D1")
            ),
            (
                "INNERGRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#D5DBE5")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
        ])
    )

    story.append(project_table)

    # ==========================================
    # OBJECTIVES
    # ==========================================

    if project.Objectives:

        story.append(
            Paragraph(
                "Project Objectives",
                section_style
            )
        )

        objectives = escape(
            str(project.Objectives)
        ).replace("\n", "<br/>")

        story.append(
            Paragraph(
                objectives,
                normal_style
            )
        )

    # ==========================================
    # PROJECT DESCRIPTION
    # ==========================================

    if project.Project_Description:

        story.append(
            Paragraph(
                "Project Description",
                section_style
            )
        )

        description = escape(
            str(project.Project_Description)
        ).replace("\n", "<br/>")

        story.append(
            Paragraph(
                description,
                normal_style
            )
        )

    # ==========================================
    # EVALUATION SCORES
    # ==========================================

    story.append(
        Paragraph(
            "Evaluation Scores",
            section_style
        )
    )

    score_data = [
        [
            Paragraph("<b>Category</b>", normal_style),
            Paragraph("<b>Score</b>", normal_style),
            Paragraph("<b>Maximum</b>", normal_style)
        ],
        [
            "Code Quality",
            str(evaluation.Code_Quality),
            "25"
        ],
        [
            "Functionality",
            str(evaluation.Functionality),
            "25"
        ],
        [
            "Innovation",
            str(evaluation.Innovation),
            "20"
        ],
        [
            "UI/UX",
            str(evaluation.UI_UX),
            "15"
        ],
        [
            "Documentation",
            str(evaluation.Documentation),
            "15"
        ],
    ]

    score_table = Table(
        score_data,
        colWidths=[300, 100, 100]
    )

    score_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#4F46E5")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.6,
                colors.HexColor("#CBD5E1")
            ),
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#F8FAFC")
                ]
            ),
            (
                "ALIGN",
                (1, 0),
                (-1, -1),
                "CENTER"
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                9
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                9
            ),
        ])
    )

    story.append(score_table)

    story.append(
        Spacer(1, 18)
    )

    # ==========================================
    # TOTAL SCORE
    # ==========================================

    total_score = evaluation.Total_Score or 0

    total_data = [
        [
            Paragraph(
                f"TOTAL SCORE<br/>"
                f"<font size='22'>{total_score}/100</font>",
                total_style
            )
        ]
    ]

    total_table = Table(
        total_data,
        colWidths=[500]
    )

    total_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, -1),
                colors.HexColor("#EEF2FF")
            ),
            (
                "BOX",
                (0, 0),
                (-1, -1),
                1.2,
                colors.HexColor("#4F46E5")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                15
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                15
            ),
        ])
    )

    story.append(total_table)

    # ==========================================
    # AI FEEDBACK
    # ==========================================

    story.append(
        Paragraph(
            "AI Feedback",
            section_style
        )
    )

    feedback = evaluation.feedback or ""

    for line in feedback.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove markdown bullet
        if line.startswith("- "):
            line = line[2:]

        if line.startswith("* "):
            line = line[2:]

        # Escape HTML
        line = escape(line)

        story.append(
            Paragraph(
                "• " + line,
                feedback_style
            )
        )

    # ==========================================
    # FOOTER
    # ==========================================

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            8
        )

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            35,
            20,
            "AI Based Diploma Project Evaluator"
        )

        canvas.drawRightString(
            A4[0] - 35,
            20,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # ==========================================
    # BUILD PDF
    # ==========================================

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    return response
