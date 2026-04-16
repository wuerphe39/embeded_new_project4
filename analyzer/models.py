import uuid
from django.db import models


class AnalysisResult(models.Model):
    share_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    playlist_id = models.CharField(max_length=100)
    playlist_name = models.CharField(max_length=255)
    playlist_cover_url = models.URLField(blank=True)
    report_text = models.TextField()
    valence = models.FloatField()
    energy = models.FloatField()
    danceability = models.FloatField()
    tempo = models.FloatField()
    acousticness = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.playlist_name} ({self.share_id})"
