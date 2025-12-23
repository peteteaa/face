# DeepFace Attribute Detection GUI

A simple GUI application for facial attribute detection using the DeepFace library.

## Features

- **Age Detection**: Estimates the age of the person in the image
- **Gender Detection**: Identifies gender with confidence scores
- **Emotion Detection**: Detects emotions (happy, sad, angry, surprise, fear, neutral, disgust)
- **Race/Ethnicity Detection**: Identifies race/ethnicity with confidence scores
- **Simple GUI**: Easy-to-use interface built with tkinter

## Installation

1. Install Python 3.8 or higher

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

Note: The first time you run the application, DeepFace will download pre-trained models automatically. This may take a few minutes and requires an internet connection.

## Usage

1. Run the application:
```bash
python deepface_gui.py
```

2. Click "Select Image" to choose an image file from your computer

3. Click "Analyze Face" to detect attributes

4. View the results in the results panel

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- GIF (.gif)

## Requirements

- Python 3.8+
- DeepFace library
- OpenCV
- TensorFlow
- Pillow

## Notes

- The application requires a clear face in the image for best results
- Analysis may take a few seconds depending on your system
- First run will download models (~500MB), so ensure you have internet connection

