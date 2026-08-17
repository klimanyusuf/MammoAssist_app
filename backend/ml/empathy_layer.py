"""
MammoAssist - Empathy Layer
Generates patient-friendly messages from AI findings
"""

def generate_patient_message(finding, confidence, abnormality_type="mass"):
    """Convert clinical finding into patient-friendly language"""
    
    if finding == 'Malignant' and confidence > 0.7:
        return f"""
## 🩺 Your AI Screening Result

The AI analysis has identified a **potential area of concern** that requires 
immediate radiologist review.

### Key Findings
- **Assessment:** {finding}
- **Confidence:** {confidence:.1%}

### What Happens Next?
1. Your radiologist will review the images
2. You'll receive a final diagnosis within 2-3 business days
3. Additional imaging or biopsy may be recommended

### Support Resources
- 📞 Patient Support: Available 24/7
- 📧 Email: support@mammoassist.org

---
**Important:** This is a preliminary AI finding. The final diagnosis 
must be made by a qualified radiologist.
"""
    elif finding == 'Benign' and confidence > 0.7:
        return f"""
## ✅ Your AI Screening Result

The AI analysis did not find any significant areas of concern.

### Key Findings
- **Assessment:** {finding}
- **Confidence:** {confidence:.1%}

### What Happens Next?
1. Your radiologist will confirm the findings
2. Continue with your regular screening schedule

---
**Important:** This is a preliminary AI finding. The final diagnosis 
must be made by a qualified radiologist.
"""
    else:
        return f"""
## 🔍 Your AI Screening Result

The AI analysis requires further review.

### Key Findings
- **Assessment:** {finding}
- **Confidence:** {confidence:.1%}

### What Happens Next?
1. A radiologist will manually review your images
2. You will receive a final report within 2-3 business days

---
**Important:** This is a preliminary AI finding. The final diagnosis 
must be made by a qualified radiologist.
"""