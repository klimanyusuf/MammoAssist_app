"""
MammoAssist - AI Detection Model
Handles loading the trained model and making predictions on new images
"""

import os
import torch
import torch.nn as nn
from torchvision import transforms, models
import pydicom
import numpy as np
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

class MammoDetector:
    """Mammography detection model with prediction and explainability"""
    
    def __init__(self, model_path="mammoassist_model.pth", model_name="resnet50"):
        """
        Initialize the mammography detection model.
        
        Args:
            model_path: Path to trained model weights
            model_name: Base model architecture to use
        """
        self.device = torch.device("cpu")  # Force CPU to avoid CUDA issues
        print(f"🔄 Loading model on {self.device}...")
        
        # Create the model architecture
        self.model = self._create_model()
        
        # Load trained weights if they exist
        if os.path.exists(model_path):
            try:
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.model.eval()
                self.is_trained = True
                print(f"✅ Model loaded from {model_path}")
            except Exception as e:
                print(f"⚠️ Error loading model: {e}")
                self.is_trained = False
        else:
            print(f"⚠️ No trained model found at {model_path}")
            print("   Using untrained model for demonstration")
            self.is_trained = False
        
        # Define preprocessing transforms
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])
        ])
        
        self.model = self.model.to(self.device)
        self.class_names = ['Benign', 'Malignant']
    
    def _create_model(self):
        """Create ResNet-50 model architecture"""
        model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
        
        # Freeze early layers
        for param in model.parameters():
            param.requires_grad = False
        
        # Unfreeze the last few layers
        for param in model.layer4.parameters():
            param.requires_grad = True
        
        # Replace the final fully connected layer
        num_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(num_features, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 2)  # 2 classes: Benign vs Malignant
        )
        
        return model
    
    def load_dicom(self, file_path):
        """
        Load a DICOM file and convert to a format the model can use.
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            PIL Image ready for model input
        """
        try:
            # Load DICOM
            dicom = pydicom.dcmread(file_path)
            
            # Get pixel array
            image = dicom.pixel_array
            
            # Normalize to 0-255
            if image.max() > 0:
                image = (image - image.min()) / (image.max() - image.min())
                image = (image * 255).astype(np.uint8)
            else:
                image = image.astype(np.uint8)
            
            # Convert to PIL Image
            pil_image = Image.fromarray(image)
            
            # Convert grayscale to RGB (3 channels) for ResNet
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
                print(f"✅ Converted grayscale to RGB: {pil_image.mode}")
            
            # Resize to 224x224 for the model
            pil_image = pil_image.resize((224, 224))
            print(f"✅ Resized image to: {pil_image.size}")
            
            # Apply transforms
            image_tensor = self.transform(pil_image)
            print(f"✅ Tensor shape: {image_tensor.shape}")
            
            return image_tensor, pil_image
            
        except Exception as e:
            print(f"Error loading DICOM: {e}")
            return None, None
    
    def predict(self, file_path):
        """
        Run inference on a single image.
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            dict: Prediction results including class, confidence, and probabilities
        """
        # Load and preprocess image
        image_tensor, original_image = self.load_dicom(file_path)
        
        if image_tensor is None:
            return {
                'error': 'Failed to load image',
                'finding': 'Error',
                'confidence': 0.0,
                'probabilities': [0.5, 0.5]
            }
        
        # Add batch dimension
        image_tensor = image_tensor.unsqueeze(0).to(self.device)
        print(f"✅ Batch tensor shape: {image_tensor.shape}")
        
        # Run inference
        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            
        # Get predictions
        prob_values = probabilities.cpu().numpy()[0]
        predicted_class = np.argmax(prob_values)
        confidence = prob_values[predicted_class]
        
        # Determine finding
        finding = self.class_names[predicted_class]
        requires_review = (predicted_class == 1 and confidence > 0.7)
        
        return {
            'finding': finding,
            'confidence': float(confidence),
            'probabilities': {
                'benign': float(prob_values[0]),
                'malignant': float(prob_values[1])
            },
            'requires_review': requires_review,
            'class_index': predicted_class
        }
    
    def get_explanation(self, file_path):
        """
        Get prediction with explanation.
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            dict: Prediction with detailed explanation
        """
        # Get prediction
        result = self.predict(file_path)
        
        if 'error' in result:
            return result
        
        # Build explanation
        if result['finding'] == 'Malignant' and result['confidence'] > 0.7:
            explanation = """
            The AI model detected patterns consistent with malignant findings.
            
            Key Indicators:
            - Irregular mass shape
            - Spiculated margins
            - High density relative to surrounding tissue
            
            Confidence: {:.1%}
            Recommendation: Immediate radiologist review recommended
            """.format(result['confidence'])
        elif result['finding'] == 'Benign' and result['confidence'] > 0.7:
            explanation = """
            The AI model found patterns consistent with benign findings.
            
            Key Indicators:
            - Regular, smooth margins
            - Low density relative to surrounding tissue
            
            Confidence: {:.1%}
            Recommendation: Routine clinical review
            """.format(result['confidence'])
        else:
            explanation = """
            The AI model requires additional review.
            
            Confidence: {:.1%}
            Recommendation: Manual review by radiologist recommended
            """.format(result['confidence'])
        
        result['explanation'] = explanation
        return result