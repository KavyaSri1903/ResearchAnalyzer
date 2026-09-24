from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import ResearchAnalysis
from .services import analyze_research, clean_research_text

class AnalyzerTests(TestCase):

    def setUp(self):
        self.password = 'Strong-password-123'
        self.user = User.objects.create_user(username='owner@example.com', email='owner@example.com', password=self.password, first_name='Owner')
        self.other = User.objects.create_user(username='other@example.com', email='other@example.com', password=self.password)

    def test_registration(self):
        response = self.client.post(reverse('register'), {'name': 'New User', 'email': 'new@example.com', 'password': self.password, 'confirm_password': self.password})
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='new@example.com').exists())

    def test_login_and_logout(self):
        response = self.client.post(reverse('login'), {'email': self.user.email, 'password': self.password})
        self.assertRedirects(response, reverse('dashboard'))
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_analysis_creation(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('new_analysis'), {'title': 'Text study', 'source_text': 'This study found a useful result. Future work should test more data.'})
        analysis = ResearchAnalysis.objects.get()
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'analyzer/analysis_detail.html')
        self.assertContains(response, 'RESEARCH ANALYSIS')
        self.assertContains(response, 'Analyze Another Paper')
        self.assertEqual(analysis.user, self.user)
        self.assertTrue(analysis.summary)

    def test_empty_analysis_submission_shows_error(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('new_analysis'), {'title': 'Empty study'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Upload a PDF or paste research text to continue.')
        self.assertEqual(ResearchAnalysis.objects.count(), 0)

    def test_analysis_can_be_downloaded(self):
        analysis = ResearchAnalysis.objects.create(user=self.user, title='Downloadable', summary='Summary')
        self.client.force_login(self.user)
        response = self.client.get(reverse('download_analysis', args=[analysis.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn('attachment; filename="research-analysis-', response['Content-Disposition'])
        self.assertContains(response, 'Summary')

    def test_analysis_access_is_user_specific(self):
        analysis = ResearchAnalysis.objects.create(user=self.user, title='Private', source_text='Private source')
        self.client.force_login(self.other)
        response = self.client.get(reverse('analysis_detail', args=[analysis.pk]))
        self.assertEqual(response.status_code, 404)

    def test_analysis_output_is_concise_and_bulleted(self):
        result = analyze_research('The study found a significant improvement in accuracy. The study found a significant improvement in accuracy. Future work should test a larger sample.')
        self.assertTrue(result['summary'].startswith('- '))
        self.assertTrue(result['key_findings'].startswith('- '))
        self.assertLessEqual(len(result['key_findings'].splitlines()), 5)

    def test_missing_evidence_uses_explicit_fallback(self):
        result = analyze_research("A short biography describes a person's career.")
        self.assertEqual(result['methodology'], 'Not clearly specified in the paper.')
        self.assertEqual(result['limitations'], 'Not clearly specified in the paper.')

    def test_citation_markers_are_removed_from_source_and_results(self):
        source = 'The study found strong results.[2][3] Further work is needed.[4-5]'
        self.assertEqual(clean_research_text(source), 'The study found strong results. Further work is needed.')
        result = analyze_research(source)
        text_values = [value for value in result.values() if isinstance(value, str)]
        self.assertNotRegex(' '.join(text_values), '\\[\\d')

    def test_dynamic_sections_omit_unsupported_topics(self):
        result = analyze_research('This paper presents a general discussion of the topic.')
        section_titles = [section['title'] for section in result['analysis_sections']]
        self.assertIn('Abstract / Summary', section_titles)
        self.assertNotIn('Research Methodology', section_titles)
        self.assertNotIn('Dataset / Data Used', section_titles)

    def test_invalid_file_extension(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.user)
        invalid_file = SimpleUploadedFile('malware.exe', b'fake content', content_type='application/x-msdownload')
        response = self.client.post(reverse('new_analysis'), {'title': 'Hack', 'uploaded_file': invalid_file})
        self.assertContains(response, 'analysis-field-error')

    def test_invalid_mime_type(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.user)
        invalid_file = SimpleUploadedFile('fake.pdf', b'MZ fake content', content_type='application/x-msdownload')
        response = self.client.post(reverse('new_analysis'), {'title': 'Disguised', 'uploaded_file': invalid_file})
        self.assertContains(response, 'analysis-field-error')

    def test_file_size_limit(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.user)
        large_file = SimpleUploadedFile('big.txt', b'x' * (11 * 1024 * 1024), content_type='text/plain')
        response = self.client.post(reverse('new_analysis'), {'title': 'Large File', 'uploaded_file': large_file})
        self.assertContains(response, 'analysis-field-error')

    def test_comparison_access_control(self):
        analysis1 = ResearchAnalysis.objects.create(user=self.user, title='My Paper 1')
        analysis2 = ResearchAnalysis.objects.create(user=self.other, title='Their Paper 2')
        self.client.force_login(self.user)
        response = self.client.get(f"{reverse('compare')}?paper={analysis1.id}&paper={analysis2.id}")
        self.assertEqual(response.status_code, 404)

    def test_pdf_report_generation(self):
        analysis = ResearchAnalysis.objects.create(user=self.user, title='Exportable', summary='Summary', analysis_sections=[{'title': 'Test', 'points': ['Point 1']}])
        self.client.force_login(self.user)
        response = self.client.get(reverse('download_analysis_pdf', args=[analysis.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertIn('attachment; filename="research-analysis-', response['Content-Disposition'])