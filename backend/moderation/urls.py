from django.urls import path
from .views import ModerateTextView, ModerateImageView, HistoryView
from .views import ModerateTextView, ModerateImageView, HistoryView, HomeView

urlpatterns = [
    path('',               HomeView.as_view(),      name='home'),
    path('moderate/text/', ModerateTextView.as_view(), name='moderate-text'),
    path('moderate/image/',ModerateImageView.as_view(),name='moderate-image'),
    path('history/',       HistoryView.as_view(),    name='history'),
]
