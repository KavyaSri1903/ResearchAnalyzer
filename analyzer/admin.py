from django.contrib import admin
from .models import ResearchAnalysis

@admin.register(ResearchAnalysis)
class ResearchAnalysisAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'user__username', 'summary', 'keywords')
    readonly_fields = ('created_at',)