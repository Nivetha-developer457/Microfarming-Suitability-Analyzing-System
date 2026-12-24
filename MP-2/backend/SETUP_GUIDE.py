"""
QUICK START GUIDE FOR TRAINED TOMATO DISEASE MODEL
===================================================

Your trained CNN model is now integrated and ready to use!

WHAT'S BEEN SET UP:
- Python 3.13 virtual environment with TensorFlow 2.21
- Tomato disease detection model with 10 disease classes
- Flask backend configured to use the new model
- Model classes loaded from: backend/ai/plant_cnn_classes.json

10 TOMATO DISEASE CLASSES SUPPORTED:
1. Bacterial spot
2. Early blight
3. Late blight
4. Leaf Mold
5. Septoria leaf spot
6. Spider mites (Two spotted spider mite)
7. Target Spot
8. Yellow Leaf Curl Virus
9. Tomato mosaic virus
10. Healthy plant

NEXT STEPS:
===========

1. UPDATE VS CODE PYTHON INTERPRETER:
   - Press: Ctrl + Shift + P
   - Type: "Python: Select Interpreter"
   - Choose: "venv_313" or the Python at:
     d:\Nivetha\Mini Project 2\.venv_313\Scripts\python.exe

2. START THE BACKEND:
   - Navigate to: MP-2/backend
   - Run: python app.py
   - Expected output: "Running on http://localhost:5000"

3. START THE FRONTEND:
   - In another terminal, navigate to: MP-2/project
   - Run: npm run dev
   - Expected output: "Local: http://localhost:5173"

4. TEST THE MODEL:
   - Open: http://localhost:5173 in your browser
   - Navigate to: Plant Health Upload
   - Upload a tomato leaf image
   - Get disease predictions with confidence scores!

PYTHON 3.13 VENV LOCATION:
==========================
d:\Nivetha\Mini Project 2\.venv_313\

ENVIRONMENT VARIABLES (Optional):
=================================
To avoid TensorFlow CPU optimization warnings, add to your terminal before running:
$env:TF_ENABLE_ONEDNN_OPTS=0

TROUBLESHOOTING:
================
If you get import errors:
1. Make sure .venv_313 is selected in VS Code
2. Close and reopen the terminal
3. Run: python -c "import tensorflow; print(tensorflow.__version__)"

If model predictions are slow:
- This is normal on CPU. The model runs on GPU if available.
- First prediction might take longer due to model initialization.

For GPU acceleration (if you have NVIDIA GPU):
- Install: pip install tensorflow-directml  (Windows with DirectML)
- Or use WSL2 with GPU support

"""

# Print this guide
import os

guide_path = os.path.join(os.path.dirname(__file__), 'SETUP_GUIDE.txt')
with open(guide_path, 'w') as f:
    f.write(__doc__)

if __name__ == '__main__':
    print(__doc__)
