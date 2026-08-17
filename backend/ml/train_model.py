"""
MammoAssist - AI Training Pipeline
Trains a deep learning model for breast cancer detection from mammograms
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms, models
import pandas as pd
import numpy as np
import pydicom
from PIL import Image
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# ------------------------------
# CONFIGURATION - UPDATED PATHS
# ------------------------------
class Config:
    # Path to your downloaded CBIS-DDSM DICOM files
    DATA_DIR = "C:/Users/Kyle/Desktop/CBIS-DDSM-Data"
    
    # Path to CSV files in the backend
    CSV_DIR = "C:/Users/Kyle/Desktop/mammoassist-fullstack/backend/csv"
    
    # Where to save the trained model
    MODEL_SAVE_PATH = "mammoassist_model.pth"
    
    # Training parameters
    IMAGE_SIZE = 224
    BATCH_SIZE = 16
    EPOCHS = 10
    LEARNING_RATE = 0.0001
    NUM_CLASSES = 2  # Benign vs Malignant
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

config = Config()
print(f"Using device: {config.DEVICE}")
print(f"Data directory: {config.DATA_DIR}")
print(f"CSV directory: {config.CSV_DIR}")
print("=" * 60)

# ------------------------------
# DATASET CLASS
# ------------------------------
class MammoDataset(Dataset):
    """Custom dataset for mammography images"""
    
    def __init__(self, csv_file, img_dir, transform=None):
        self.data = pd.read_csv(csv_file)
        self.img_dir = img_dir
        self.transform = transform
        
        # Filter for mass cases only - CASE INSENSITIVE (lowercase)
        self.data = self.data[self.data['abnormality type'].str.lower() == 'mass']
        
        # Map pathology to labels: BENIGN=0, MALIGNANT=1
        self.label_map = {'BENIGN': 0, 'BENIGN_WITHOUT_CALLBACK': 0, 'MALIGNANT': 1}
        self.data = self.data[self.data['pathology'].isin(self.label_map.keys())]
        self.data['label'] = self.data['pathology'].map(self.label_map)
        
        # Extract folder names from paths - using fixed_file_path
        self.data['folder_name'] = self.data['fixed_file_path'].apply(lambda x: x.split('/')[0])
        
        print(f"Loaded {len(self.data)} cases from {csv_file}")
        print(f"  Benign: {sum(self.data['label'] == 0)}")
        print(f"  Malignant: {sum(self.data['label'] == 1)}")
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        
        # Build the DICOM file path - using fixed_file_path
        dcm_path = os.path.join(self.img_dir, row['fixed_file_path'])
        
        try:
            # Load DICOM
            dicom = pydicom.dcmread(dcm_path)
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
            
            # Apply transforms
            if self.transform:
                pil_image = self.transform(pil_image)
            
            label = torch.tensor(row['label'], dtype=torch.long)
            return pil_image, label
            
        except Exception as e:
            print(f"⚠️ Error loading {dcm_path}: {e}")
            # Return dummy data if error
            dummy = torch.zeros(3, config.IMAGE_SIZE, config.IMAGE_SIZE)
            return dummy, torch.tensor(0, dtype=torch.long)

# ------------------------------
# DATA TRANSFORMS
# ------------------------------
def get_transforms():
    train_transform = transforms.Compose([
        transforms.Resize((config.IMAGE_SIZE, config.IMAGE_SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((config.IMAGE_SIZE, config.IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    return train_transform, val_transform

# ------------------------------
# MODEL DEFINITION
# ------------------------------
def create_model(num_classes=2):
    """Create a ResNet-50 model with transfer learning"""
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
        nn.Linear(256, num_classes)
    )
    
    return model

# ------------------------------
# TRAINING FUNCTIONS
# ------------------------------
def train_one_epoch(model, dataloader, optimizer, criterion, device):
    model.train()
    running_loss = 0.0
    all_preds = []
    all_labels = []
    
    for images, labels in tqdm(dataloader, desc="Training"):
        images, labels = images.to(device), labels.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        _, preds = torch.max(outputs, 1)
        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())
    
    epoch_loss = running_loss / len(dataloader)
    epoch_acc = accuracy_score(all_labels, all_preds)
    
    return epoch_loss, epoch_acc

def validate(model, dataloader, criterion, device):
    model.eval()
    running_loss = 0.0
    all_preds = []
    all_labels = []
    all_probs = []
    
    with torch.no_grad():
        for images, labels in tqdm(dataloader, desc="Validation"):
            images, labels = images.to(device), labels.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            probs = torch.softmax(outputs, dim=1)
            _, preds = torch.max(outputs, 1)
            
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
            all_probs.extend(probs[:, 1].cpu().numpy())
    
    epoch_loss = running_loss / len(dataloader)
    epoch_acc = accuracy_score(all_labels, all_preds)
    auc = roc_auc_score(all_labels, all_probs) if len(set(all_labels)) > 1 else 0.0
    
    return epoch_loss, epoch_acc, auc

# ------------------------------
# EVALUATION & VISUALIZATION
# ------------------------------
def plot_confusion_matrix(y_true, y_pred, save_path="confusion_matrix.png"):
    """Plot and save confusion matrix"""
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Benign', 'Malignant'],
                yticklabels=['Benign', 'Malignant'])
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.tight_layout()
    plt.savefig(save_path)
    print(f"✅ Confusion matrix saved to {save_path}")
    plt.show()

def plot_training_history(train_losses, val_losses, train_accs, val_accs, save_path="training_history.png"):
    """Plot training history"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Loss plot
    ax1.plot(train_losses, label='Train Loss', marker='o')
    ax1.plot(val_losses, label='Val Loss', marker='o')
    ax1.set_title('Training and Validation Loss')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Loss')
    ax1.legend()
    ax1.grid(True)
    
    # Accuracy plot
    ax2.plot(train_accs, label='Train Acc', marker='o')
    ax2.plot(val_accs, label='Val Acc', marker='o')
    ax2.set_title('Training and Validation Accuracy')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Accuracy')
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig(save_path)
    print(f"✅ Training history saved to {save_path}")
    plt.show()

# ------------------------------
# MAIN TRAINING LOOP
# ------------------------------
def main():
    print("=" * 60)
    print("MammoAssist - AI Training Pipeline")
    print("=" * 60)
    
    # Check if data exists
    if not os.path.exists(config.DATA_DIR):
        print(f"❌ Data directory not found: {config.DATA_DIR}")
        print("Please make sure your DICOM images are downloaded.")
        return
    
    # Check CSV files - Use fixed CSV files
    train_csv = os.path.join(config.CSV_DIR, "mass_case_description_train_set_fixed.csv")
    test_csv = os.path.join(config.CSV_DIR, "mass_case_description_test_set_fixed.csv")
    
    # If test fixed doesn't exist, use training data for testing
    if not os.path.exists(test_csv):
        print(f"⚠️ Test fixed CSV not found. Using training data for testing...")
        test_csv = train_csv
    
    if not os.path.exists(train_csv):
        print(f"❌ CSV files not found in: {config.CSV_DIR}")
        print("Please make sure CSV files are in the csv folder.")
        return
    
    # Load datasets
    train_transform, val_transform = get_transforms()
    
    print("\n📊 Loading datasets...")
    train_dataset = MammoDataset(train_csv, config.DATA_DIR, transform=train_transform)
    test_dataset = MammoDataset(test_csv, config.DATA_DIR, transform=val_transform)
    
    train_loader = DataLoader(train_dataset, batch_size=config.BATCH_SIZE, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=config.BATCH_SIZE, shuffle=False)
    
    # Create model
    print("\n🧠 Creating model...")
    model = create_model(config.NUM_CLASSES)
    model = model.to(config.DEVICE)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=config.LEARNING_RATE)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=3, factor=0.5)
    
    # Training loop
    print(f"\n🚀 Training on {config.DEVICE}")
    print(f"Training samples: {len(train_dataset)}")
    print(f"Test samples: {len(test_dataset)}")
    print(f"Batch size: {config.BATCH_SIZE}")
    print(f"Epochs: {config.EPOCHS}")
    print("\n" + "=" * 60)
    
    # Track metrics
    train_losses, val_losses = [], []
    train_accs, val_accs = [], []
    best_accuracy = 0.0
    
    for epoch in range(1, config.EPOCHS + 1):
        print(f"\n📈 Epoch {epoch}/{config.EPOCHS}")
        print("-" * 40)
        
        # Train
        train_loss, train_acc = train_one_epoch(model, train_loader, optimizer, criterion, config.DEVICE)
        
        # Validate
        val_loss, val_acc, val_auc = validate(model, test_loader, criterion, config.DEVICE)
        
        # Store metrics
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        train_accs.append(train_acc)
        val_accs.append(val_acc)
        
        print(f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f}")
        print(f"Val Loss:   {val_loss:.4f} | Val Acc:   {val_acc:.4f} | AUC: {val_auc:.4f}")
        
        # Save best model
        if val_acc > best_accuracy:
            best_accuracy = val_acc
            torch.save(model.state_dict(), config.MODEL_SAVE_PATH)
            print(f"✅ New best model saved! (Accuracy: {best_accuracy:.4f})")
        
        scheduler.step(val_loss)
    
    # Final evaluation
    print("\n" + "=" * 60)
    print("📊 Final Evaluation")
    print("=" * 60)
    
    # Load best model
    if os.path.exists(config.MODEL_SAVE_PATH):
        model.load_state_dict(torch.load(config.MODEL_SAVE_PATH))
        model.eval()
        
        # Get predictions
        all_preds, all_labels, all_probs = [], [], []
        with torch.no_grad():
            for images, labels in test_loader:
                images = images.to(config.DEVICE)
                outputs = model(images)
                probs = torch.softmax(outputs, dim=1)
                _, preds = torch.max(outputs, 1)
                
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.numpy())
                all_probs.extend(probs[:, 1].cpu().numpy())
        
        # Metrics
        final_acc = accuracy_score(all_labels, all_preds)
        final_auc = roc_auc_score(all_labels, all_probs)
        
        print(f"\n✅ Test Accuracy: {final_acc:.4f}")
        print(f"✅ AUC-ROC: {final_auc:.4f}")
        print("\n📋 Classification Report:")
        print(classification_report(all_labels, all_preds, 
                                    target_names=['Benign', 'Malignant']))
        
        # Visualizations
        print("\n📊 Generating visualizations...")
        plot_confusion_matrix(all_labels, all_preds)
        plot_training_history(train_losses, val_losses, train_accs, val_accs)
    else:
        print("⚠️ No model saved during training.")
    
    print("\n" + "=" * 60)
    print(f"✅ Training complete!")
    print(f"Best validation accuracy: {best_accuracy:.4f}")
    print(f"Model saved to: {config.MODEL_SAVE_PATH}")
    print("=" * 60)

if __name__ == "__main__":
    main()