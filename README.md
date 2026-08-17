# 🩺 MammoAssist

AI-Powered Breast Cancer Screening Support with Explainable AI and Psychosocial Well-being

## Overview

MammoAssist is a full-stack application that uses deep learning (ResNet-50) to detect breast cancer from mammogram DICOM images. It provides:

- 🔬 **AI Detection** - Computer vision model trained on CBIS-DDSM dataset
- 🧠 **Explainable AI** - Grad-CAM heatmaps showing what the AI focused on
- 💬 **LLM Chat** - AI assistant for patients and radiologists (powered by Groq)
- 🎯 **Role-Based Dashboards** - Separate views for patients and radiologists
- 🩺 **Empathy Layer** - Patient-friendly, reassuring communication

## Conference

This project was developed for the **Research Puporse (ETPW 2026)**.

## Tech Stack

- **Frontend:** React + Vite + Material-UI
- **Backend:** Django REST Framework
- **ML Model:** ResNet-50 with PyTorch
- **Database:** PostgreSQL (Neon)
- **LLM:** Groq API
- **Explainability:** Grad-CAM

## Dataset

The model is trained on the **CBIS-DDSM** (Curated Breast Imaging Subset of DDSM) dataset containing mammogram images with pathology labels (benign/malignant).

## Features

### Patient Dashboard
- Upload DICOM mammograms
- View AI analysis results with confidence scores
- See Grad-CAM heatmaps
- Chat with AI assistant
- Understand results in plain language

### Radiologist Dashboard
- Clinical review interface
- BI-RADS category suggestions
- Detailed AI explanations
- Clinical recommendations

## Quick Start

### Backend
```bash
cd backend
python -m venv backend-env
# Windows: backend-env\Scripts\activate
# Mac/Linux: source backend-env/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

Frontend
bash
cd frontend
npm install
npm run dev
Sample Users
Patient: patient1 / Patient123!

Radiologist: radiologist1 / Radiologist123!

Environment Variables
Create a .env file in the root directory (see .env.example):

env
# Database
DB_HOST=your-db-host
DB_PORT=5432
DB_USER=your-user
DB_PASSWORD=your-password
DB_NAME=your-db

# Django
DJANGO_SECRET_KEY=your-secret-key

# LLM (Groq)
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
API Endpoints
Endpoint	Method	Description
/api/auth/login/	POST	User login with JWT
/api/auth/register/	POST	User registration
/api/analyze/	POST	Upload and analyze DICOM
/api/chat/	POST	LLM chat with context
/api/screenings/	GET	Get screening history


# Explainable AI (XAI)
The model uses Grad-CAM (Gradient-weighted Class Activation Mapping) to generate heatmaps that show which regions of the mammogram influenced the AI's decision. This provides:

Transparency - See why the AI made its prediction

Trust - Verify the AI's reasoning

Education - Learn what features are important

# Empathy Layer
The empathy layer translates clinical findings into patient-friendly language:

Reduces anxiety by providing context

Uses non-alarming language

Provides clear next steps

Offers support resources

# LLM Integration
The application uses Groq's ultra-fast inference for real-time chat:

Patient Mode: Empathetic, reassuring responses

Radiologist Mode: Clinical, evidence-based responses

Context-Aware: Results are included in the conversation

# Deployment
This app is deployed on Hugging Face Spaces:

Backend: https://huggingface.co/spaces/YOUR_USERNAME/mammoassist-backend

Frontend: https://huggingface.co/spaces/YOUR_USERNAME/mammoassist-ui

# Training the Model
To retrain the model:

bash
cd backend
python ml/train_model.py
The training script will:

# Load the CBIS-DDSM dataset

# Train a ResNet-50 model for 10 epochs

# Save the best model as mammoassist_model.pth

# Project Structure
text
mammoassist-fullstack/
├── backend/
│   ├── api/              # Django REST API
│   ├── mammoassist/      # Django settings
│   ├── ml/               # ML models and training
│   ├── csv/              # Dataset CSV files
│   ├── requirements.txt
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API services
│   │   └── styles/       # CSS styles
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md
License
MIT

Acknowledgments
CBIS-DDSM dataset providers

ETPW 2026 Conference

OpenRouter and Groq for LLM access

The Cancer Imaging Archive (TCIA)

text

**Save and close** (Ctrl+S, then close Notepad).

---

## ✅ Also Update `.env.example` Complete

```powershell
notepad .env.example
Complete version:

env
# Database (Neon PostgreSQL)
DB_HOST=ep-your-db-host-pooler.your-region.aws.neon.tech
DB_PORT=5432
DB_USER=your-db-username
DB_PASSWORD=your-db-password
DB_NAME=neondb

# Django
DJANGO_SECRET_KEY=django-insecure-key-change-in-production

# JWT
JWT_SECRET=your-jwt-secret-key-change-in-production

# LLM (Groq) - Recommended for speed
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key-here

# Optional: OpenRouter fallback
# LLM_PROVIDER=openrouter
# OPENROUTER_API_KEY=your-openrouter-key
Save and close.


