#!/usr/bin/env python3
"""
Camera Permission Diagnostic Tool
Helps diagnose camera access issues on macOS
"""
import cv2
import sys
import time

def check_camera():
    print("=" * 60)
    print("Camera Permission Diagnostic Tool")
    print("=" * 60)
    print()
    
    # Step 1: Try to open camera
    print("Step 1: Attempting to open camera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ FAILED: Could not open camera device")
        print("\nPossible causes:")
        print("  • No camera connected")
        print("  • Camera hardware failure")
        print("  • Camera driver issue")
        return False
    
    print("✅ Camera device opened successfully")
    print()
    
    # Step 2: Set properties
    print("Step 2: Setting camera properties...")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    print("✅ Properties set")
    print()
    
    # Step 3: Wait for initialization
    print("Step 3: Waiting for camera to initialize...")
    time.sleep(0.5)
    print("✅ Wait complete")
    print()
    
    # Step 4: Try to read frames
    print("Step 4: Attempting to read frames...")
    success_count = 0
    fail_count = 0
    
    for i in range(10):
        ret, frame = cap.read()
        if ret and frame is not None:
            success_count += 1
            if i == 0:
                print(f"  Frame {i+1}: ✅ Success (size: {frame.shape})")
            else:
                print(f"  Frame {i+1}: ✅ Success")
        else:
            fail_count += 1
            print(f"  Frame {i+1}: ❌ Failed to read")
        time.sleep(0.1)
    
    print()
    print(f"Results: {success_count} successful, {fail_count} failed")
    
    cap.release()
    
    if success_count == 0:
        print()
        print("=" * 60)
        print("❌ DIAGNOSIS: Camera permission issue")
        print("=" * 60)
        print()
        print("The camera device opens but cannot read frames.")
        print("This is typically a PERMISSION issue on macOS.")
        print()
        print("SOLUTION:")
        print("1. Open System Settings (or System Preferences)")
        print("2. Go to Privacy & Security > Camera")
        print("3. Look for 'Python' or 'python3' in the list")
        print("4. Enable the toggle next to it")
        print("5. If Python is not listed:")
        print("   - Run this script again")
        print("   - macOS should prompt: 'Python wants to use the camera'")
        print("   - Click 'Allow' when prompted")
        print("6. Restart the application and try again")
        print()
        return False
    elif fail_count > 0:
        print()
        print("=" * 60)
        print("⚠️  WARNING: Intermittent camera access")
        print("=" * 60)
        print()
        print("Some frames failed to read. This might indicate:")
        print("  • Camera permission partially granted")
        print("  • Camera being used by another app")
        print("  • Camera hardware issue")
        print()
        print("Try:")
        print("  • Closing other apps that might use the camera")
        print("  • Restarting Terminal")
        print("  • Checking System Settings > Privacy & Security > Camera")
        print()
        return True
    else:
        print()
        print("=" * 60)
        print("✅ SUCCESS: Camera is working correctly!")
        print("=" * 60)
        print()
        print("All frames read successfully. Camera permissions are correct.")
        print("You should be able to use the live recognition feature.")
        print()
        return True

if __name__ == "__main__":
    try:
        success = check_camera()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

