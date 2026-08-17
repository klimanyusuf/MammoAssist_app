from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User, ScreeningHistory
from .serializers import UserSerializer, ScreeningHistorySerializer
import os
import tempfile

class AuthViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return self.queryset.filter(id=self.request.user.id)

class ScreeningViewSet(viewsets.ModelViewSet):
    queryset = ScreeningHistory.objects.all()
    serializer_class = ScreeningHistorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def analyze(self, request):
        file = request.FILES.get('image')
        if not file:
            return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.dcm') as tmp_file:
            for chunk in file.chunks():
                tmp_file.write(chunk)
            temp_path = tmp_file.name
        
        # Run analysis (placeholder until ML model is ready)
        try:
            # For now, return a placeholder response
            result = {
                'finding': 'Benign',
                'confidence': 0.85,
                'requires_review': False,
                'probabilities': {'benign': 0.85, 'malignant': 0.15},
                'explanation': 'This is a placeholder analysis. ML model integration coming soon.'
            }
            
            # Save to history
            screening = ScreeningHistory.objects.create(
                user=request.user,
                image_path=temp_path,
                ai_finding=result.get('finding'),
                ai_confidence=result.get('confidence'),
                birads_category='1'
            )
            
            return Response({
                'screening_id': screening.id,
                'result': result
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.unlink(temp_path)