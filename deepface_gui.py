import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import cv2
from deepface import DeepFace
import threading
import time


class DeepFaceGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ABG Detector 3000")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f0f0")
        
        # Variables
        self.is_live = False
        self.cap = None
        self.live_thread = None
        self.frame_count = 0
        self.last_analysis_time = 0
        self.analysis_interval = 30  # Analyze every 30 frames (about 1 second at 30fps)
        
        # Create UI elements
        self.create_widgets()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def create_widgets(self):
        # Title
        title_label = tk.Label(
            self.root,
            text="ABG Detector 3000",
            font=("Arial", 18, "bold"),
            bg="#f0f0f0",
            fg="#333"
        )
        title_label.pack(pady=10)
        
        # Mode selection frame
        mode_frame = tk.Frame(self.root, bg="#f0f0f0")
        mode_frame.pack(pady=5)
        
        mode_label = tk.Label(
            mode_frame,
            text="Mode:",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            fg="#333"
        )
        mode_label.pack(side=tk.LEFT, padx=5)
        
        # Live recognition button
        self.live_button = tk.Button(
            mode_frame,
            text="Start Live Recognition",
            command=self.toggle_live_recognition,
            font=("Arial", 12),
            bg="#FF5722",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.live_button.pack(side=tk.LEFT, padx=5)
        
        # Image display frame
        image_frame = tk.Frame(self.root, bg="#f0f0f0")
        image_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Image label (for both static images and live video)
        self.image_label = tk.Label(
            image_frame,
            text="No image selected / Live feed will appear here",
            bg="#000",
            relief=tk.SUNKEN,
            borderwidth=2,
            fg="white"
        )
        self.image_label.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        self.image_label.image = None  # Initialize image reference
        
        # Results frame
        results_frame = tk.Frame(self.root, bg="#f0f0f0")
        results_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Results label
        results_title = tk.Label(
            results_frame,
            text="Detection Results:",
            font=("Arial", 14, "bold"),
            bg="#f0f0f0",
            fg="#333"
        )
        results_title.pack(anchor=tk.W)
        
        # Results text widget with scrollbar
        scrollbar = tk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.results_text = tk.Text(
            results_frame,
            height=10,
            width=50,
            font=("Courier", 10),
            bg="#fff",
            relief=tk.SUNKEN,
            borderwidth=2,
            yscrollcommand=scrollbar.set,
            wrap=tk.WORD
        )
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.results_text.yview)
        
        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Ready - Select an image to begin",
            bg="#e0e0e0",
            anchor=tk.W,
            padx=10,
            pady=5,
            font=("Arial", 9)
        )
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        
    
    def toggle_live_recognition(self):
        """Start or stop live recognition"""
        if not self.is_live:
            self.start_live_recognition()
        else:
            self.stop_live_recognition()
    
    def try_open_camera(self, index=0, backend=None):
        """Try to open camera with different methods"""
        try:
            if backend:
                # Try with specific backend (e.g., AVFoundation on macOS)
                self.cap = cv2.VideoCapture(index, backend)
            else:
                # Try default method
                self.cap = cv2.VideoCapture(index)
            
            if not self.cap.isOpened():
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Wait for initialization
            time.sleep(0.5)
            
            # Try to read a frame
            for attempt in range(5):
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    return True
                time.sleep(0.2)
            
            # If we got here, couldn't read frames
            self.cap.release()
            self.cap = None
            return False
            
        except Exception:
            if self.cap:
                self.cap.release()
                self.cap = None
            return False
    
    def start_live_recognition(self):
        """Start live face recognition from webcam"""
        try:
            # Try multiple methods to access camera
            success = False
            methods_tried = []
            
            # Method 1: Try default OpenCV (index 0)
            methods_tried.append("Default OpenCV (index 0)")
            if self.try_open_camera(0):
                success = True
                methods_tried.append("✅ Success with default method")
            else:
                if self.cap:
                    self.cap.release()
                    self.cap = None
            
            # Method 2: Try AVFoundation backend (macOS native)
            if not success:
                methods_tried.append("AVFoundation backend (macOS)")
                try:
                    # AVFoundation backend code
                    backend_avfoundation = cv2.CAP_AVFOUNDATION
                    if self.try_open_camera(0, backend_avfoundation):
                        success = True
                        methods_tried.append("✅ Success with AVFoundation")
                    else:
                        if self.cap:
                            self.cap.release()
                            self.cap = None
                except Exception as e:
                    methods_tried.append(f"❌ AVFoundation failed: {str(e)}")
            
            # Method 3: Try different camera indices
            if not success:
                for idx in [1, 2]:
                    methods_tried.append(f"Camera index {idx}")
                    if self.try_open_camera(idx):
                        success = True
                        methods_tried.append(f"✅ Success with index {idx}")
                        break
                    else:
                        if self.cap:
                            self.cap.release()
                            self.cap = None
            
            if not success:
                error_msg = (
                    "Could not access camera with any method.\n\n"
                    f"Methods tried:\n" + "\n".join(f"• {m}" for m in methods_tried) + "\n\n"
                    "This usually means:\n"
                    "1. Camera permission not granted to Python\n"
                    "2. Camera is being used by another app\n"
                    "3. Camera hardware issue\n\n"
                    "To grant permission:\n"
                    "• Go to System Settings > Privacy & Security > Camera\n"
                    "• Look for 'Python' or 'python3' in the list\n"
                    "• Enable the toggle next to it\n"
                    "• If Python is not listed:\n"
                    "  - Run this app again\n"
                    "  - macOS should prompt: 'Python wants to use the camera'\n"
                    "  - Click 'Allow' when prompted\n"
                    "• Restart the application after granting permission\n\n"
                    "Alternative: Try closing other apps that might use the camera\n"
                    "(Zoom, FaceTime, Photo Booth, etc.)"
                )
                messagebox.showerror("Camera Error", error_msg)
                return
            
            # Success! Continue with initialization
            self.is_live = True
            self.frame_count = 0
            self.last_analysis_time = 0
            
            # Update UI
            self.live_button.config(text="Stop Live Recognition", bg="#F44336")
            self.status_label.config(text="Live recognition active - Camera initialized...")
            
            # Clear results
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "Live recognition started. Video feed will appear above...")
            
            # Start live processing thread
            self.live_thread = threading.Thread(target=self.process_live_frames)
            self.live_thread.daemon = True
            self.live_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start live recognition: {str(e)}")
            self.is_live = False
            if self.cap is not None:
                self.cap.release()
                self.cap = None
    
    def stop_live_recognition(self):
        """Stop live face recognition"""
        self.is_live = False
        
        # Release camera
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        
        # Update UI
        self.live_button.config(text="Start Live Recognition", bg="#FF5722")
        self.status_label.config(text="Live recognition stopped")
        
        # Clear video display
        self.image_label.config(image="", text="No image selected / Live feed will appear here")
        self.image_label.image = None
    
    def process_live_frames(self):
        """Process frames from webcam in real-time"""
        last_results = None
        
        while self.is_live and self.cap is not None:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                self.frame_count += 1
                
                # Analyze every N frames to avoid lag
                should_analyze = (self.frame_count % self.analysis_interval == 0)
                
                # Process frame - always display, but analyze periodically
                display_frame = frame.copy()
                current_results = last_results  # Use last results for display
                
                if should_analyze:
                    try:
                        # Analyze face in the frame (in a separate thread to avoid blocking)
                        result = DeepFace.analyze(
                            img_path=frame,
                            actions=['age', 'gender', 'race', 'emotion'],
                            enforce_detection=False,
                            silent=True
                        )
                        
                        if isinstance(result, list):
                            result = result[0]
                        
                        current_results = result
                        last_results = result  # Store for next frames
                        
                    except Exception as e:
                        # Face not detected or error - continue with last results
                        pass
                
                # Draw bounding box and overlay HUD text if we have results
                if current_results:
                    try:
                        info_lines = []
                        ethnicity_value = None
                        if 'age' in current_results:
                            info_lines.append(f"Age: {current_results['age']:.0f}")
                        if 'dominant_gender' in current_results:
                            info_lines.append(f"Gender: {current_results['dominant_gender']}")
                        if 'dominant_emotion' in current_results:
                            info_lines.append(f"Emotion: {current_results['dominant_emotion']}")
                        if 'dominant_race' in current_results:
                            ethnicity_value = current_results['dominant_race']
                            info_lines.append(f"Ethnicity: {ethnicity_value}")

                        # 1) Draw HUD in top-left corner (always visible when we have results)
                        hud_x = 10
                        hud_y_start = 30
                        for i, line in enumerate(info_lines):
                            text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                            y1 = hud_y_start + i * 22 - text_size[1] - 4
                            y2 = hud_y_start + i * 22 + 4
                            cv2.rectangle(
                                display_frame,
                                (hud_x - 4, y1),
                                (hud_x + text_size[0] + 4, y2),
                                (0, 0, 0),
                                -1,
                            )
                            cv2.putText(
                                display_frame,
                                line,
                                (hud_x, hud_y_start + i * 22),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                (0, 255, 0),
                                2,
                            )

                        # 2) If we have a face region, also draw box and text near the face
                        if 'region' in current_results:
                            region = current_results['region']
                            x = region['x']
                            y = region['y']
                            w = region['w']
                            h = region['h']

                            # Draw rectangle around face
                            cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                            # Draw text near face
                            text_y = y - 10 if y > 40 else y + h + 20
                            for i, line in enumerate(info_lines):
                                text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                                cv2.rectangle(
                                    display_frame,
                                    (x, text_y - 15 + i * 15),
                                    (x + text_size[0] + 5, text_y + i * 15 + 5),
                                    (0, 0, 0),
                                    -1,
                                )
                                cv2.putText(
                                    display_frame,
                                    line,
                                    (x + 2, text_y + i * 15),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.5,
                                    (0, 255, 0),
                                    1,
                                )

                        # 3) Always draw a \"huzz\" overlay on the right side.
                        #    Color depends on ethnicity: green when asian, red otherwise.
                        h, w, _ = display_frame.shape
                        label = "huzz"
                        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)[0]
                        # Position: right-center of the frame
                        x1 = w - text_size[0] - 20
                        y_center = h // 2
                        y1 = y_center - text_size[1] - 10
                        y2 = y_center + 10

                        # Choose color based on ethnicity
                        if ethnicity_value and str(ethnicity_value).lower() == "asian":
                            text_color = (0, 255, 0)  # green
                        else:
                            text_color = (0, 0, 255)  # red

                        # Background box
                        cv2.rectangle(
                            display_frame,
                            (x1 - 6, y1 - 4),
                            (x1 + text_size[0] + 6, y2 + 4),
                            (0, 0, 0),
                            -1,
                        )
                        # Text
                        cv2.putText(
                            display_frame,
                            label,
                            (x1, y_center),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.9,
                            text_color,
                            2,
                        )
                    except Exception:
                        # Skip drawing if there's an error in overlay
                        pass
                
                # Convert frame to display format
                display_frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                display_frame_pil = Image.fromarray(display_frame_rgb)
                
                # Resize to fit display (maintain aspect ratio)
                display_frame_pil.thumbnail((640, 480), Image.Resampling.LANCZOS)
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(image=display_frame_pil)
                
                # Update display in main thread - always update display
                self.root.after(0, self.update_live_display, photo, current_results)
                
                # Small delay to control frame rate
                time.sleep(0.033)  # ~30 fps
                
            except Exception as e:
                if self.is_live:
                    error_msg = str(e)
                    self.root.after(0, lambda msg=error_msg: self.status_label.config(
                        text=f"Error processing frame: {msg}"))
                break
        
        # Cleanup when loop ends
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def update_live_display(self, photo, results):
        """Update the GUI with live video frame and results"""
        if not self.is_live:
            return
        
        try:
            # Update video display - ensure we keep a reference to prevent garbage collection
            self.image_label.config(image=photo, text="")
            # CRITICAL: Keep a reference to prevent garbage collection
            self.image_label.image = photo
        except Exception as e:
            # If display update fails, log but continue
            pass
        
        # Update results if available
        if results:
            try:
                output = "=" * 50 + "\n"
                output += "LIVE FACE DETECTION RESULTS\n"
                output += "=" * 50 + "\n\n"
                
                # Age
                if 'age' in results:
                    output += f"Age: {results['age']:.1f} years\n"
                
                # Gender
                if 'dominant_gender' in results:
                    gender = results['dominant_gender']
                    gender_confidence = results.get('gender', {})
                    if isinstance(gender_confidence, dict):
                        gender_confidence = gender_confidence.get(gender, 0)
                    output += f"Gender: {gender} ({gender_confidence:.1f}%)\n"
                
                # Emotion
                if 'dominant_emotion' in results:
                    emotion = results['dominant_emotion']
                    emotion_confidence = results.get('emotion', {})
                    if isinstance(emotion_confidence, dict):
                        emotion_confidence = emotion_confidence.get(emotion, 0)
                    output += f"Emotion: {emotion} ({emotion_confidence:.1f}%)\n"
                
                # Ethnicity
                if 'dominant_race' in results:
                    ethnicity = results['dominant_race']
                    ethnicity_confidence = results.get('race', {})
                    if isinstance(ethnicity_confidence, dict):
                        ethnicity_confidence = ethnicity_confidence.get(ethnicity, 0)
                    output += f"Ethnicity: {ethnicity} ({ethnicity_confidence:.1f}%)\n"
                
                output += "\n" + "=" * 50 + "\n"
                output += "DETAILED BREAKDOWN:\n"
                output += "=" * 50 + "\n\n"
                
                # Detailed emotion breakdown
                if 'emotion' in results and isinstance(results['emotion'], dict):
                    output += "Emotions:\n"
                    for emotion, confidence in sorted(results['emotion'].items(), 
                                                     key=lambda x: x[1], reverse=True):
                        output += f"  {emotion}: {confidence:.2f}%\n"
                    output += "\n"
                
                # Detailed ethnicity breakdown
                if 'race' in results and isinstance(results['race'], dict):
                    output += "Ethnicity:\n"
                    for ethnicity, confidence in sorted(results['race'].items(), 
                                                   key=lambda x: x[1], reverse=True):
                        output += f"  {ethnicity}: {confidence:.2f}%\n"
                    output += "\n"
                
                # Detailed gender breakdown
                if 'gender' in results and isinstance(results['gender'], dict):
                    output += "Gender:\n"
                    for gender, confidence in sorted(results['gender'].items(), 
                                                    key=lambda x: x[1], reverse=True):
                        output += f"  {gender}: {confidence:.2f}%\n"
                
                # Print to console
                print(f"\n[Live Detection - Frame {self.frame_count}]")
                print("-" * 50)
                if 'age' in results:
                    print(f"Age: {results['age']:.1f} years")
                if 'dominant_gender' in results:
                    gender = results['dominant_gender']
                    gender_conf = results.get('gender', {})
                    if isinstance(gender_conf, dict):
                        gender_conf = gender_conf.get(gender, 0)
                    print(f"Gender: {gender} ({gender_conf:.1f}%)")
                if 'dominant_emotion' in results:
                    emotion = results['dominant_emotion']
                    emotion_conf = results.get('emotion', {})
                    if isinstance(emotion_conf, dict):
                        emotion_conf = emotion_conf.get(emotion, 0)
                    print(f"Emotion: {emotion} ({emotion_conf:.1f}%)")
                if 'dominant_race' in results:
                    ethnicity = results['dominant_race']
                    ethnicity_conf = results.get('race', {})
                    if isinstance(ethnicity_conf, dict):
                        ethnicity_conf = ethnicity_conf.get(ethnicity, 0)
                    print(f"Ethnicity: {ethnicity} ({ethnicity_conf:.1f}%)")
                print("-" * 50)
                
                # Update results text
                self.results_text.delete(1.0, tk.END)
                self.results_text.insert(tk.END, output)
                
                self.status_label.config(text=f"Live recognition active - Face detected! (Frame {self.frame_count})")
                
            except Exception as e:
                pass  # Silently handle display errors
        else:
            self.status_label.config(text=f"Live recognition active - Looking for faces... (Frame {self.frame_count})")
    
    def on_closing(self):
        """Handle window close event"""
        if self.is_live:
            self.stop_live_recognition()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = DeepFaceGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

