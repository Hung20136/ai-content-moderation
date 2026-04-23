from rest_framework import serializers
from .models import ModerationLog

class ModerationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModerationLog
        fields = ['id', 'content_type', 'content', 'label', 'score', 'created_at']