from .services import analyze_research, clean_research_text, extract_document_text
from .models import ResearchAnalysis
from .forms import EmailLoginForm, RegistrationForm, ResearchAnalysisForm
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import logging
logger = logging.getLogger(__name__)

def home(request):
    return render(request, 'analyzer/index.html')

def register_view(request):
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your account was created. You can now log in.')
        return redirect('login')
    return render(request, 'analyzer/register.html', {'form': form})

def login_view(request):
    form = EmailLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.cleaned_data['user'])
        return redirect(request.GET.get('next') or 'dashboard')
    return render(request, 'analyzer/login.html', {'form': form})

@login_required
def logout_view(request):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    logout(request)
    return redirect('home')

@login_required
def dashboard(request):
    analyses = ResearchAnalysis.objects.filter(user=request.user)
    total_analyses = analyses.count()
    uploaded_count = analyses.filter(uploaded_file__isnull=False).count()
    file_type_counts = {'PDF': 0, 'DOCX': 0, 'PPTX': 0, 'XLSX': 0, 'TXT': 0}
    for analysis in analyses:
        if analysis.uploaded_file:
            filename = analysis.uploaded_file.name.lower()
            if filename.endswith('.pdf'):
                file_type_counts['PDF'] += 1
            elif filename.endswith('.docx'):
                file_type_counts['DOCX'] += 1
            elif filename.endswith('.pptx'):
                file_type_counts['PPTX'] += 1
            elif filename.endswith('.xlsx'):
                file_type_counts['XLSX'] += 1
            elif filename.endswith('.txt'):
                file_type_counts['TXT'] += 1
    monthly_counts = {}
    for analysis in analyses:
        key = (analysis.created_at.year, analysis.created_at.month)
        monthly_counts[key] = monthly_counts.get(key, 0) + 1
    monthly_data = sorted(monthly_counts.items())
    file_type_labels = list(file_type_counts.keys())
    file_type_values = list(file_type_counts.values())
    month_labels = [f'{year}-{month:02d}' for (year, month), _ in monthly_data]
    month_values = [count for _, count in monthly_data]
    return render(request, 'analyzer/dashboard.html', {'analyses': analyses[:5], 'total_analyses': total_analyses, 'uploaded_count': uploaded_count, 'file_type_labels': file_type_labels, 'file_type_values': file_type_values, 'month_labels': month_labels, 'month_values': month_values})

@login_required
def new_analysis(request):
    form = ResearchAnalysisForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        analysis = form.save(commit=False)
        analysis.user = request.user
        source_text = form.cleaned_data.get('source_text', '').strip()
        uploaded_file = form.cleaned_data.get('uploaded_file')
        if uploaded_file:
            try:
                extracted_text = extract_document_text(uploaded_file)
            except Exception as error:
                logger.error('File extraction error: %s', error, exc_info=True)
                form.add_error('uploaded_file', 'This file could not be read. Please choose a valid PDF, DOCX, PPTX, XLSX or TXT file.')
                return render(request, 'analyzer/new_analysis.html', {'form': form})
            if extracted_text.strip():
                source_text = extracted_text
        if not source_text:
            form.add_error(None, 'No readable research text was found in the submission.')
            return render(request, 'analyzer/new_analysis.html', {'form': form})
        analysis.source_text = clean_research_text(source_text)
        if not analysis.source_text:
            form.add_error(None, 'No readable research text was found in the submission.')
            return render(request, 'analyzer/new_analysis.html', {'form': form})
        analysis_result = analyze_research(analysis.source_text)
        for field, value in analysis_result.items():
            if hasattr(analysis, field):
                setattr(analysis, field, value)
        analysis.save()
        return render(request, 'analyzer/analysis_detail.html', {'analysis': analysis})
    return render(request, 'analyzer/new_analysis.html', {'form': form})

@login_required
def analysis_detail(request, analysis_id):
    analysis = get_object_or_404(ResearchAnalysis, pk=analysis_id, user=request.user)
    return render(request, 'analyzer/analysis_detail.html', {'analysis': analysis})

@login_required
def download_analysis(request, analysis_id):
    analysis = get_object_or_404(ResearchAnalysis, pk=analysis_id, user=request.user)
    sections = [('Research Title', analysis.title)]
    for section in analysis.result_sections:
        sections.append((section['title'], '\n'.join((f'- {point}' for point in section['points']))))
    content = 'RESEARCH ANALYSIS\n\n' + '\n\n'.join((f'{heading}\n{value}' for heading, value in sections))
    response = HttpResponse(content, content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="research-analysis-{analysis.pk}.txt"'
    return response

@login_required
def history(request):
    analyses = ResearchAnalysis.objects.filter(user=request.user)
    query = request.GET.get('q', '').strip()
    doc_type = request.GET.get('type', '').strip()
    if query:
        analyses = analyses.filter(title__icontains=query)
    if doc_type:
        analyses = analyses.filter(uploaded_file__icontains=f'.{doc_type.lower()}')
    return render(request, 'analyzer/history.html', {'analyses': analyses, 'query': query, 'doc_type': doc_type})

@login_required
def compare_analyses(request):
    paper_ids = request.GET.getlist('paper')
    if len(paper_ids) != 2:
        return redirect('history')
    paper1 = get_object_or_404(ResearchAnalysis, pk=paper_ids[0], user=request.user)
    paper2 = get_object_or_404(ResearchAnalysis, pk=paper_ids[1], user=request.user)

    def get_points(paper, title):
        for sec in paper.result_sections:
            if sec['title'] == title:
                return sec['points']
        return []
    sections = ['Main Objective', 'Research Methodology', 'Dataset / Data Used', 'Techniques / Algorithms', 'Important Results', 'Limitations', 'Research Gaps', 'Important Keywords']
    comparison = []
    for sec_title in sections:
        comparison.append({'title': sec_title, 'paper1_points': get_points(paper1, sec_title), 'paper2_points': get_points(paper2, sec_title)})
    return render(request, 'analyzer/compare.html', {'paper1': paper1, 'paper2': paper2, 'comparison': comparison})

@login_required
def download_analysis_pdf(request, analysis_id):
    analysis = get_object_or_404(ResearchAnalysis, pk=analysis_id, user=request.user)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="research-analysis-{analysis.pk}.pdf"'
    doc = SimpleDocTemplate(response, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    styles = getSampleStyleSheet()
    Story = []
    Story.append(Paragraph('ResearchAnalyzer', styles['Title']))
    Story.append(Spacer(1, 12))
    Story.append(Paragraph(analysis.title, styles['Heading1']))
    Story.append(Spacer(1, 24))
    for section in analysis.result_sections:
        Story.append(Paragraph(section['title'], styles['Heading2']))
        Story.append(Spacer(1, 6))
        list_items = []
        for point in section['points']:
            list_items.append(ListItem(Paragraph(point, styles['Normal'])))
        if list_items:
            Story.append(ListFlowable(list_items, bulletType='bullet'))
            Story.append(Spacer(1, 12))
    doc.build(Story)
    return response

@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def custom_admin_panel(request):
    if not request.user.is_authenticated or not request.user.is_superuser:
        return redirect('login')
    users = User.objects.all().order_by('-date_joined')
    analyses = ResearchAnalysis.objects.all().order_by('-created_at')
    return render(request, 'analyzer/admin_panel.html', {'users': users, 'analyses': analyses, 'total_users': users.count(), 'total_analyses': analyses.count()})