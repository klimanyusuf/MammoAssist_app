"""
MammoAssist - LLM Views
Handles conversational AI chat for patients and radiologists
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .llm_co_pilot import get_llm_response, ChatHistory
import json

class LLMChatView(APIView):
    """API endpoint for LLM chat"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user_message = request.data.get('message')
        context = request.data.get('context', {})
        user_role = request.user.role
        session_id = request.data.get('session_id')
        
        if not user_message:
            return Response({'error': 'No message provided'}, status=400)
        
        try:
            print(f"💬 LLM Chat: {user_role} asked: {user_message[:50]}...")
            
            # Get LLM response with context
            response = get_llm_response(
                user_message=user_message,
                user_data={
                    'username': request.user.username,
                    'full_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
                    'role': request.user.role,
                    'email': request.user.email
                },
                screening_result=context.get('screening_result'),
                role=user_role
            )
            
            return Response({
                'response': response,
                'role': 'assistant',
                'session_id': session_id
            })
            
        except Exception as e:
            print(f"❌ LLM error: {str(e)}")
            return Response({'error': str(e)}, status=500)
    
    def get(self, request):
        """Get chat history for the current user"""
        return Response({
            'history': []  # We'll implement chat history storage later
        })