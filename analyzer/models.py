from django.contrib.auth.models import User
from django.db import models

class ResearchAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='research_analyses')
    title = models.CharField(max_length=255)
    uploaded_file = models.FileField(upload_to='research_papers/', blank=True, null=True)
    source_text = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    keywords = models.TextField(blank=True)
    key_findings = models.TextField(blank=True)
    methodology = models.TextField(blank=True)
    important_results = models.TextField(blank=True)
    strengths = models.TextField(blank=True)
    limitations = models.TextField(blank=True)
    research_gaps = models.TextField(blank=True)
    future_scope = models.TextField(blank=True)
    suggested_research_ideas = models.TextField(blank=True)
    analysis_sections = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def file_extension(self):
        import os
        if self.uploaded_file:
            ext = os.path.splitext(self.uploaded_file.name)[1][1:].upper()
            return ext
        return 'UNKNOWN'

    @property
    def result_sections(self):
        if self.analysis_sections:
            return self.analysis_sections
        legacy_sections = (('Abstract / Summary', self.summary), ('Key Findings', self.key_findings), ('Research Methodology', self.methodology), ('Important Results', self.important_results), ('Strengths', self.strengths), ('Limitations', self.limitations), ('Research Gaps', self.research_gaps), ('Future Scope', self.future_scope), ('Suggested Research Ideas', self.suggested_research_ideas), ('Important Keywords', self.keywords))
        return [{'title': title, 'points': value.splitlines()} for title, value in legacy_sections if value]

    def __str__(self):
        return self.title