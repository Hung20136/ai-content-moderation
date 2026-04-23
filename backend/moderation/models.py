from django.db import models

class ModerationLog(models.Model):
    CONTENT_TYPES = [('text', 'Text'), ('image', 'Image')]
    LABELS = [('SAFE', 'Safe'), ('TOXIC', 'Toxic'), ('SENSITIVE', 'Sensitive')]

    content_type = models.CharField(max_length=10, choices=CONTENT_TYPES)
    content      = models.TextField(blank=True)
    label        = models.CharField(max_length=20, choices=LABELS)
    score        = models.FloatField(default=0.0)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.label}] {self.content_type} - {self.created_at}"