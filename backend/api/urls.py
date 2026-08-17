from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet, UserViewSet, ScreeningViewSet
from ml.views import AnalyzeMammogramView
from ml.llm_views import LLMChatView

router = DefaultRouter()
router.register('auth', AuthViewSet, basename='auth')
router.register('users', UserViewSet, basename='users')
router.register('screenings', ScreeningViewSet, basename='screenings')

urlpatterns = [
    path('', include(router.urls)),
    path('analyze/', AnalyzeMammogramView.as_view(), name='analyze'),
    path('chat/', LLMChatView.as_view(), name='chat'),
]