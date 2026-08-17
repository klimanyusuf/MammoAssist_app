"""
MammoAssist - ML Views
Handles DICOM analysis with AI detection and XAI
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser
from .mammo_model import MammoDetector
from .xai import GradCAM
from .empathy_layer import generate_patient_message
import os
import tempfile
import base64
from PIL import Image
import io
import numpy as np

# Initialize the detector (will load model on first use)
detector = MammoDetector()

class AnalyzeMammogramView(APIView):
    """API endpoint for analyzing mammogram DICOM files"""
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]
    
    def post(self, request):
        file = request.FILES.get('image')
        if not file:
            return Response({'error': 'No image provided'}, status=400)
        
        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.dcm') as tmp:
            for chunk in file.chunks():
                tmp.write(chunk)
            temp_path = tmp.name
        
        try:
            print(f"🔬 Analyzing: {temp_path}")
            
            # Run AI detection
            result = detector.get_explanation(temp_path)
            
            if 'error' in result:
                return Response({'error': result['error']}, status=500)
            
            # Generate empathy message
            patient_message = generate_patient_message(
                result.get('finding', 'Unknown'),
                result.get('confidence', 0)
            )
            
            # Generate Grad-CAM heatmap
            _, original_image = detector.load_dicom(temp_path)
            image_tensor, _ = detector.load_dicom(temp_path)
            
            if image_tensor is not None and original_image is not None:
                input_tensor = image_tensor.unsqueeze(0).to(detector.device)
                
                grad_cam = GradCAM(detector.model, 'layer4')
                heatmap, _ = grad_cam.generate_heatmap(input_tensor)
                overlay = grad_cam.overlay_heatmap(original_image, heatmap)
                
                # Convert overlay to base64
                overlay_pil = Image.fromarray(overlay)
                buffer = io.BytesIO()
                overlay_pil.save(buffer, format='PNG')
                overlay_base64 = base64.b64encode(buffer.getvalue()).decode()
            else:
                overlay_base64 = None
            
            # Determine BI-RADS category
            birads_category = '4' if result.get('finding') == 'Malignant' and result.get('confidence', 0) > 0.7 else '1'
            
            return Response({
                'finding': result.get('finding', 'Unknown'),
                'confidence': result.get('confidence', 0),
                'requires_review': result.get('requires_review', False),
                'probabilities': result.get('probabilities', {}),
                'explanation': result.get('explanation', ''),
                'patient_message': patient_message,
                'heatmap': overlay_base64,
                'birads_category': birads_category,
                'status': 'success'
            })
            
        except Exception as e:
            print(f"❌ Analysis error: {str(e)}")
            return Response({'error': str(e)}, status=500)
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.unlink(temp_path)
                print(f"🧹 Cleaned up: {temp_path}")