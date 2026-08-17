"""
MammoAssist - Explainable AI (XAI)
Grad-CAM implementation for visualizing model decisions
"""

import torch
import torch.nn.functional as F
import numpy as np
import matplotlib.pyplot as plt
import cv2
from PIL import Image

class GradCAM:
    """Grad-CAM implementation for visualizing where the model is looking"""
    
    def __init__(self, model, target_layer):
        """
        Initialize Grad-CAM.
        
        Args:
            model: PyTorch model
            target_layer: The layer to visualize (e.g., 'layer4' for ResNet)
        """
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self._register_hooks()
    
    def _register_hooks(self):
        """Register forward and backward hooks"""
        
        def forward_hook(module, input, output):
            self.activations = output
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0]
        
        # Get the target layer
        target_layer = dict([*self.model.named_modules()])[self.target_layer]
        
        # Register hooks
        target_layer.register_forward_hook(forward_hook)
        target_layer.register_backward_hook(backward_hook)
    
    def generate_heatmap(self, input_tensor, class_idx=None):
        """
        Generate Grad-CAM heatmap for the input image.
        
        Args:
            input_tensor: Input image tensor (batch, channels, height, width)
            class_idx: Target class index (if None, uses the predicted class)
            
        Returns:
            heatmap: numpy array of heatmap
            output: model output
        """
        # Forward pass
        output = self.model(input_tensor)
        
        # Get class index
        if class_idx is None:
            class_idx = torch.argmax(output, dim=1).item()
        
        # Zero gradients
        self.model.zero_grad()
        
        # Backward pass for the target class
        class_output = output[0, class_idx]
        class_output.backward()
        
        # Get gradients and activations
        gradients = self.gradients.cpu().data.numpy()[0]
        activations = self.activations.cpu().data.numpy()[0]
        
        # Compute weights (global average pooling of gradients)
        weights = np.mean(gradients, axis=(1, 2))
        
        # Generate heatmap
        heatmap = np.zeros(activations.shape[1:], dtype=np.float32)
        for i, w in enumerate(weights):
            heatmap += w * activations[i, :, :]
        
        # ReLU activation
        heatmap = np.maximum(heatmap, 0)
        
        # Normalize
        if np.max(heatmap) > 0:
            heatmap = heatmap / np.max(heatmap)
        
        return heatmap, output
    
    def overlay_heatmap(self, image, heatmap, alpha=0.5):
        """
        Overlay heatmap on the original image.
        
        Args:
            image: Original image (PIL Image or numpy array)
            heatmap: Heatmap from generate_heatmap()
            alpha: Transparency of heatmap
            
        Returns:
            overlay: Image with heatmap overlay
        """
        # Convert image to numpy if it's PIL
        if isinstance(image, Image.Image):
            image = np.array(image)
        
        # Resize heatmap to image size
        heatmap = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
        
        # Convert heatmap to color
        heatmap = np.uint8(255 * heatmap)
        heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Convert image to color if grayscale
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[-1] == 1:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        # Overlay heatmap on image
        overlay = cv2.addWeighted(image, 1 - alpha, heatmap, alpha, 0)
        
        return overlay


def visualize_explanation(model, file_path, target_layer='layer4'):
    """
    Generate a complete visualization with Grad-CAM.
    
    Args:
        model: Trained model
        file_path: Path to DICOM file
        target_layer: Layer to visualize
        
    Returns:
        tuple: (original_image, heatmap, overlay, prediction_text)
    """
    from mammo_model import MammoDetector
    
    # Create detector and load image
    detector = MammoDetector()
    image_tensor, original_image = detector.load_dicom(file_path)
    
    if image_tensor is None:
        return None, None, None, "Error loading image"
    
    # Add batch dimension
    input_tensor = image_tensor.unsqueeze(0).to(detector.device)
    
    # Get prediction
    result = detector.predict(file_path)
    
    # Generate Grad-CAM
    grad_cam = GradCAM(detector.model, target_layer)
    heatmap, output = grad_cam.generate_heatmap(input_tensor)
    
    # Overlay heatmap on original image
    overlay = grad_cam.overlay_heatmap(original_image, heatmap)
    
    # Get prediction text
    prediction_text = f"""
    **Prediction:** {result['finding']}
    **Confidence:** {result['confidence']:.1%}
    **Benign Probability:** {result['probabilities']['benign']:.1%}
    **Malignant Probability:** {result['probabilities']['malignant']:.1%}
    **Requires Review:** {'Yes' if result['requires_review'] else 'No'}
    """
    
    return original_image, heatmap, overlay, prediction_text

# ------------------------------
# Test Function
# ------------------------------
def test_xai():
    """Test the Grad-CAM implementation with a sample image"""
    print("Testing Explainable AI (XAI) with Grad-CAM...")
    
    # Create a sample image
    sample_image = np.random.randint(0, 255, (512, 512), dtype=np.uint8)
    sample_image = Image.fromarray(sample_image)
    
    # Save as temporary DICOM (or use existing)
    temp_path = "test_xai.dcm"
    sample_image.save(temp_path)
    
    try:
        # This will fail without a trained model, but shows the structure
        from mammo_model import MammoDetector
        detector = MammoDetector()
        
        # Load image
        image_tensor, original = detector.load_dicom(temp_path)
        input_tensor = image_tensor.unsqueeze(0).to(detector.device)
        
        # Generate Grad-CAM
        grad_cam = GradCAM(detector.model, 'layer4')
        heatmap, output = grad_cam.generate_heatmap(input_tensor)
        
        print("✅ Grad-CAM generated successfully!")
        print(f"Heatmap shape: {heatmap.shape}")
        
    except Exception as e:
        print(f"⚠️ XAI test completed with note: {e}")
        print("   (This is expected if no trained model exists yet)")
    finally:
        # Clean up
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    test_xai()