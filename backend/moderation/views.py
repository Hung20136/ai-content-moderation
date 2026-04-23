from rest_framework.views import APIView
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import render
from .models import ModerationLog
from .serializers import ModerationLogSerializer
from .ai_text import analyze_text
from .ai_image import analyze_image, save_upload


class HomeView(APIView):
    def get(self, request):
        return render(request, 'index.html')


@method_decorator(csrf_exempt, name='dispatch')
class ModerateTextView(APIView):
    def post(self, request):
        text = request.data.get('text', '').strip()
        if not text:
            return Response({'error': 'Text không được để trống'}, status=400)
        result = analyze_text(text)
        ModerationLog.objects.create(
            content_type='text',
            content=text[:200],
            label=result['label'],
            score=result['toxicity']
        )
        return Response(result, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class ModerateImageView(APIView):
    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'Không có file ảnh'}, status=400)
        allowed = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
        if file.content_type not in allowed:
            return Response({'error': 'Chỉ chấp nhận JPEG, PNG, WebP, GIF'}, status=400)
        if file.size > 10 * 1024 * 1024:
            return Response({'error': 'File quá lớn (tối đa 10MB)'}, status=400)
        path = save_upload(file.read(), file.name)
        result = analyze_image(path)
        ModerationLog.objects.create(
            content_type='image',
            content=file.name,
            label=result.get('label', 'ERROR'),
            score=1.0 if result.get('is_sensitive') else 0.0
        )
        return Response(result, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class HistoryView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 20))
        logs = ModerationLog.objects.all()[:limit]
        serializer = ModerationLogSerializer(logs, many=True)
        return Response(serializer.data)