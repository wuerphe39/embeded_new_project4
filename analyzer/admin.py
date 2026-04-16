from django.contrib import admin
from .models import AnalysisResult


@admin.register(AnalysisResult)
class AnalysisResultAdmin(admin.ModelAdmin):
    list_display = ('playlist_name', 'share_id', 'created_at')
    readonly_fields = ('share_id', 'created_at')
