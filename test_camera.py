#!/usr/bin/env python3
"""Simple script to test camera access"""
import cv2
import sys

print("Testing camera access...")
print("If you see a permission prompt, click 'Allow'")

# Try to open camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("\n❌ ERROR: Could not open camera!")
    print("\nPossible reasons:")
    print("1. Camera permission not granted to Terminal")
    print("2. Camera is being used by another application")
    print("3. No camera is connected")
    print("\nTo grant permission:")
    print("1. Go to System Settings > Privacy & Security > Camera")
    print("2. Enable Terminal (or your terminal app)")
    print("3. Run this script again")
    sys.exit(1)

print("✅ Camera opened successfully!")
print("Waiting for camera to initialize...")

# Wait a moment for camera to initialize
import time
time.sleep(0.5)

print("Reading test frames...")
# Try reading a few frames (sometimes first frame is empty)
for i in range(5):
    ret, frame = cap.read()
    if ret and frame is not None:
        print(f"✅ Successfully read frame! Frame size: {frame.shape}")
        print("Camera is working correctly!")
        break
    time.sleep(0.1)
else:
    print("❌ Could not read frame from camera after multiple attempts")
    print("This might indicate:")
    print("- Camera permission issue")
    print("- Camera hardware problem")
    print("- Camera being used by another app")

cap.release()
print("\nTest complete!")

