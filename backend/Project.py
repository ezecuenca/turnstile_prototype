import cv2
import os
import torch
import numpy as np
from PIL import Image
from ultralytics import YOLO
from facenet_pytorch import InceptionResnetV1  # We need this for the recognizer
from torchvision import transforms  # Needed for image pre-processing


# Face Recognition System Class
class FaceRecognitionSystem:
    """
    A system that combines face detection (YOLOv8-Face) with face recognition (FaceNet).
    """

    def __init__(self):
        self.device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
        print(f'Running on device: {self.device}')

        # --- BRAIN 1: THE DETECTOR (Using your new yolov8s-face model) ---
        try:
            # This line now points to your new, more accurate model file
            self.detector = YOLO('yolov8s-face-lindevs.pt')
            print("Face Detector (YOLOv8s-Face) loaded.")
        except Exception as e:
            print(f"Error loading YOLOv8s-Face model: {e}")
            print("Please make sure 'yolov8s-face-lindevs.pt' is in your project directory.")
            raise

        # --- BRAIN 2: THE RECOGNIZER (FaceNet - This is unchanged) ---
        self.recognizer = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        print("Face Recognizer (FaceNet) loaded.")
        
        # --- BRAIN 3: OBJECT DETECTOR (YOLOv8n for phone/paper detection) ---
        try:
            self.object_detector = YOLO('yolov8n.pt')  # Pre-trained on COCO dataset
            print("Object Detector (YOLOv8n) loaded for anti-spoofing.")
        except Exception as e:
            print(f"Warning: Object detector not loaded: {e}")
            self.object_detector = None

        self.known_face_embeddings = {}
        self.known_face_names = []
        
        # Anti-spoofing variables - BALANCED for speed and accuracy
        self.frame_buffer = []  # Store recent frames for motion analysis
        self.buffer_size = 5   # Reduced for faster first scans
        self.motion_threshold = 500  # Minimum motion required for liveness
        self.detection_history = []  # Track detection results for consistency
        self.max_history = 10  # Reduced for faster processing

    def reset_detection_state(self):
        """Reset the anti-spoofing detection state - useful for new sessions"""
        self.frame_buffer = []
        self.detection_history = []
        print("🔄 Anti-spoofing detection state reset")
    
    def detect_objects_in_frame(self, frame):
        """
        Detect objects that might be used for spoofing (phones, tablets, books, paper)
        Returns: (is_suspicious, detected_objects_list)
        """
        if self.object_detector is None:
            return False, []
        
        try:
            # Run object detection
            results = self.object_detector(frame, verbose=False, conf=0.4)
            
            if not results or len(results) == 0:
                return False, []
            
            # COCO dataset class IDs for suspicious objects:
            # 63: laptop, 67: cell phone, 73: book, 77: cell phone (alternative)
            suspicious_classes = {
                63: 'laptop',
                67: 'cell phone', 
                73: 'book',
                77: 'cell phone'
            }
            
            detected_objects = []
            for result in results:
                if hasattr(result, 'boxes') and result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        
                        if class_id in suspicious_classes and confidence > 0.4:
                            obj_name = suspicious_classes[class_id]
                            detected_objects.append({
                                'object': obj_name,
                                'confidence': confidence,
                                'class_id': class_id
                            })
                            print(f"📱 Detected {obj_name} with confidence {confidence:.2f}")
            
            is_suspicious = len(detected_objects) > 0
            return is_suspicious, detected_objects
            
        except Exception as e:
            print(f"Error in object detection: {e}")
            return False, []

    def detect_liveness(self, frame, face_bbox):
        """
        Enhanced anti-spoofing liveness detection using multiple techniques:
        1. Motion detection - real faces have micro-movements
        2. Texture analysis - photos have different texture patterns
        3. Face depth analysis - photos appear flatter
        4. Screen/phone detection - detect digital displays
        5. Color analysis - screens have different color characteristics
        """
        x1, y1, x2, y2 = face_bbox
        face_region = frame[int(y1):int(y2), int(x1):int(x2)]
        
        if face_region.size == 0:
            return False, "No face region"
        
        # Convert to grayscale for analysis
        gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # 1. MOTION DETECTION (Enhanced)
        motion_score = self._analyze_motion(gray_face)
        
        # 2. TEXTURE ANALYSIS - Photos have different texture patterns
        texture_score = self._analyze_texture(gray_face)
        
        # 3. FACE DEPTH ANALYSIS - Check for 3D characteristics
        depth_score = self._analyze_depth(face_region)
        
        # 4. SCREEN/PHONE DETECTION - New enhanced detection
        screen_score = self._detect_screen_display(face_region)
        
        # 5. COLOR ANALYSIS - Screen color characteristics
        color_score = self._analyze_color_characteristics(face_region)
        
        # 6. FREQUENCY ANALYSIS - Screen refresh patterns
        frequency_score = self._analyze_frequency_patterns(gray_face)
        
        # Enhanced scoring with MORE weight on screen and color detection
        liveness_score = (
            (motion_score * 0.20) + 
            (texture_score * 0.15) + 
            (depth_score * 0.15) + 
            (screen_score * 0.30) +  # Increased from 0.20 to 0.30
            (color_score * 0.15) +    # Increased from 0.10 to 0.15
            (frequency_score * 0.05)
        )
        
        # CONSISTENCY CHECK - Track detection history to prevent adaptation
        self.detection_history.append({
            'liveness_score': liveness_score,
            'screen_score': screen_score,
            'color_score': color_score,
            'motion_score': motion_score
        })
        
        # Keep only recent history
        if len(self.detection_history) > self.max_history:
            self.detection_history.pop(0)
        
        # IMPROVED THRESHOLD LOGIC WITH ENHANCED SCREEN DETECTION
        # Check if showing VERY STRONG screen indicators (both low)
        if screen_score < 0.3 and color_score < 0.3:
            # Very strong screen indicators detected - be strict
            is_live = liveness_score > 0.70
            reason = f"Motion: {motion_score:.2f}, Texture: {texture_score:.2f}, Depth: {depth_score:.2f}, Screen: {screen_score:.2f}, Color: {color_score:.2f}, Freq: {frequency_score:.2f} [STRONG SCREEN DETECTED]"
        elif len(self.detection_history) < 3:
            # Initial detections - VERY lenient to allow real faces on first scan
            is_live = liveness_score > 0.40  # Extra lenient for first scan to prevent false negatives
            reason = f"Motion: {motion_score:.2f}, Texture: {texture_score:.2f}, Depth: {depth_score:.2f}, Screen: {screen_score:.2f}, Color: {color_score:.2f}, Freq: {frequency_score:.2f} [INITIAL]"
        elif len(self.detection_history) < 5:
            # Early detections - moderate threshold
            is_live = liveness_score > 0.55  # Slightly more lenient for early scans
            reason = f"Motion: {motion_score:.2f}, Texture: {texture_score:.2f}, Depth: {depth_score:.2f}, Screen: {screen_score:.2f}, Color: {color_score:.2f}, Freq: {frequency_score:.2f} [EARLY]"
        else:
            # Full anti-adaptation logic for established sessions
            recent_screen_scores = [h['screen_score'] for h in self.detection_history[-5:]]
            recent_color_scores = [h['color_score'] for h in self.detection_history[-5:]]
            
            avg_screen_score = sum(recent_screen_scores) / len(recent_screen_scores)
            avg_color_score = sum(recent_color_scores) / len(recent_color_scores)
            
            # If consistently showing screen-like characteristics (BOTH low), be more strict
            if avg_screen_score < 0.35 and avg_color_score < 0.35:
                # Increase threshold for screen-like inputs
                is_live = liveness_score > 0.75  # Stricter threshold
                reason = f"Motion: {motion_score:.2f}, Texture: {texture_score:.2f}, Depth: {depth_score:.2f}, Screen: {screen_score:.2f}, Color: {color_score:.2f}, Freq: {frequency_score:.2f} [SCREEN-STRICT]"
            else:
                is_live = liveness_score > 0.63  # Normal threshold
                reason = f"Motion: {motion_score:.2f}, Texture: {texture_score:.2f}, Depth: {depth_score:.2f}, Screen: {screen_score:.2f}, Color: {color_score:.2f}, Freq: {frequency_score:.2f}"
        
        return is_live, reason
    
    
    def _analyze_texture(self, gray_face):
        """Analyze texture patterns - photos have different characteristics"""
        if gray_face.size == 0:
            return 0.0
        
        # Calculate Local Binary Pattern (LBP) for texture analysis
        # Simple texture analysis using gradient magnitude
        grad_x = cv2.Sobel(gray_face, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray_face, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate gradient magnitude
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Calculate texture score based on gradient variation
        texture_variance = np.var(gradient_magnitude)
        
        # Normalize texture score (0-1)
        # Real faces typically have higher texture variance
        texture_score = min(texture_variance / 1000, 1.0)
        
        return texture_score
    
    def _analyze_depth(self, face_region):
        """Analyze face depth characteristics"""
        if face_region.size == 0:
            return 0.0
        
        # Convert to grayscale
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Calculate edge density - real faces have more natural edge patterns
        edges = cv2.Canny(blurred, 50, 150)
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        
        # Calculate histogram distribution
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist_variance = np.var(hist)
        
        # Combine edge and histogram features
        depth_score = (edge_density * 0.6) + (min(hist_variance / 10000, 1.0) * 0.4)
        
        return min(depth_score, 1.0)

    def _detect_screen_display(self, face_region):
        """Detect if the face is displayed on a screen/phone"""
        if face_region.size == 0:
            return 1.0  # Assume real if no region
        
        # Convert to different color spaces for analysis
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(face_region, cv2.COLOR_BGR2LAB)
        
        # 1. MOIRE PATTERN DETECTION
        # Screens often create moiré patterns when captured by cameras
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # Apply FFT to detect periodic patterns typical of screens
        f_transform = np.fft.fft2(gray)
        f_shift = np.fft.fftshift(f_transform)
        magnitude_spectrum = np.log(np.abs(f_shift) + 1)
        
        # Look for high frequency patterns (screen pixels) - more aggressive
        high_freq_energy = np.sum(magnitude_spectrum[magnitude_spectrum > np.percentile(magnitude_spectrum, 90)])
        moire_score = min(high_freq_energy / 7000, 1.0)  # More sensitive to screen patterns
        
        # 2. PIXEL GRID DETECTION
        # Look for regular pixel patterns
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate gradient regularity
        grad_var_x = np.var(sobelx)
        grad_var_y = np.var(sobely)
        regularity_score = 1.0 - min((grad_var_x + grad_var_y) / 1000, 1.0)
        
        # 3. SCREEN REFLECTION DETECTION
        # Screens have characteristic reflections and glare
        # Look for bright spots and reflections
        bright_pixels = np.sum(gray > 240) / gray.size
        reflection_score = min(bright_pixels * 10, 1.0)
        
        # Combine screen detection scores (lower = more likely screen)
        screen_detection_score = (moire_score * 0.4) + (regularity_score * 0.4) + (reflection_score * 0.2)
        
        # Invert score - higher score means more likely to be real
        return 1.0 - screen_detection_score

    def _analyze_color_characteristics(self, face_region):
        """Analyze color characteristics that differ between real faces and screens"""
        if face_region.size == 0:
            return 1.0
        
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        
        # 1. COLOR TEMPERATURE ANALYSIS
        # Screens often have cooler color temperatures
        b, g, r = cv2.split(face_region)
        
        # Calculate color temperature indicator
        blue_ratio = np.mean(b) / (np.mean(r) + 1)  # +1 to avoid division by zero
        
        # Real faces typically have warmer tones (lower blue ratio) - more aggressive
        temp_score = max(0, 1.0 - (blue_ratio - 0.75) * 3)  # More aggressive penalty for cool tones
        
        # 2. SATURATION ANALYSIS
        # Screens often have oversaturated or undersaturated colors
        saturation = hsv[:, :, 1]
        sat_mean = np.mean(saturation)
        sat_std = np.std(saturation)
        
        # Real faces have moderate saturation with good variation
        ideal_sat_range = (50, 150)  # Ideal saturation range for real faces
        sat_score = 1.0 if ideal_sat_range[0] <= sat_mean <= ideal_sat_range[1] else 0.5
        
        # 3. COLOR DISTRIBUTION ANALYSIS
        # Real faces have natural color gradients
        hist_b = cv2.calcHist([b], [0], None, [256], [0, 256])
        hist_g = cv2.calcHist([g], [0], None, [256], [0, 256])
        hist_r = cv2.calcHist([r], [0], None, [256], [0, 256])
        
        # Calculate color distribution naturalness
        color_variance = np.var(hist_r) + np.var(hist_g) + np.var(hist_b)
        distribution_score = min(color_variance / 100000, 1.0)
        
        # Combine color scores
        color_score = (temp_score * 0.4) + (sat_score * 0.3) + (distribution_score * 0.3)
        
        return min(color_score, 1.0)

    def _analyze_frequency_patterns(self, gray_face):
        """Analyze frequency patterns to detect screen refresh rates"""
        if len(self.frame_buffer) < 5:
            return 1.0  # Not enough frames for frequency analysis
        
        # Analyze temporal changes across frames
        temporal_diffs = []
        
        for i in range(1, min(len(self.frame_buffer), 6)):
            prev_frame = self.frame_buffer[i-1]
            curr_frame = self.frame_buffer[i]
            
            if prev_frame.shape == curr_frame.shape:
                diff = np.mean(cv2.absdiff(prev_frame, curr_frame))
                temporal_diffs.append(diff)
        
        if len(temporal_diffs) < 2:
            return 1.0
        
        # Look for periodic patterns (screen refresh)
        temporal_var = np.var(temporal_diffs)
        
        # Real faces have more random temporal variations
        # Screens might have periodic refresh patterns
        frequency_score = min(temporal_var / 100, 1.0)
        
        return frequency_score

    def _analyze_motion(self, gray_face):
        """Enhanced motion analysis with improved initial detection"""
        # Add current frame to buffer
        self.frame_buffer.append(gray_face)
        
        # Keep only recent frames
        if len(self.frame_buffer) > self.buffer_size:
            self.frame_buffer.pop(0)
        
        # IMPROVED: More lenient for initial frames to avoid false negatives
        if len(self.frame_buffer) < 2:
            # For very first frame, give a moderate score to avoid blocking
            return 0.7  # Give benefit of doubt for first detection
        elif len(self.frame_buffer) < 3:
            # For second frame, still be lenient
            return 0.6
        
        # Calculate motion between recent frames
        motion_total = 0
        frame_count = 0
        motion_variations = []
        
        for i in range(1, len(self.frame_buffer)):
            prev_frame = self.frame_buffer[i-1]
            curr_frame = self.frame_buffer[i]
            
            # Resize frames to same size if different
            if prev_frame.shape != curr_frame.shape:
                min_height = min(prev_frame.shape[0], curr_frame.shape[0])
                min_width = min(prev_frame.shape[1], curr_frame.shape[1])
                prev_frame = cv2.resize(prev_frame, (min_width, min_height))
                curr_frame = cv2.resize(curr_frame, (min_width, min_height))
            
            # Calculate absolute difference
            diff = cv2.absdiff(prev_frame, curr_frame)
            motion = np.sum(diff)
            motion_total += motion
            motion_variations.append(motion)
            frame_count += 1
        
        if frame_count == 0:
            return 0.0
        
        avg_motion = motion_total / frame_count
        
        # Enhanced motion analysis - look for natural variation
        motion_variance = np.var(motion_variations) if len(motion_variations) > 1 else 0
        
        # Real faces have both motion and variation in motion
        base_motion_score = min(avg_motion / (self.motion_threshold * 2), 1.0)  # Increased threshold
        variation_score = min(motion_variance / 10000, 1.0)
        
        # Combine motion and variation scores
        enhanced_motion_score = (base_motion_score * 0.7) + (variation_score * 0.3)
        
        return enhanced_motion_score

    def get_embedding(self, face_image):
        """
        Helper function to get a facial embedding from a cropped PIL image.
        """
        # FaceNet was trained on 160x160 images that are normalized.
        # We must perform this same preprocessing.
        preprocess = transforms.Compose([
            transforms.Resize((160, 160)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
        ])

        face_tensor = preprocess(face_image).unsqueeze(0)  # Add batch dimension

        with torch.no_grad():
            embedding = self.recognizer(face_tensor.to(self.device))
        return embedding

    def build_database(self, database_path):
        """
        Loads images from the database folder, creates embeddings, and stores them.
        """
        print(f"Building face database from path: {database_path}...")
        if not os.path.exists(database_path):
            print(f"Error: Database path '{database_path}' not found.")
            return

        # CRITICAL FIX: Clear existing embeddings before rebuilding
        self.known_face_embeddings = {}
        print("Cleared existing face embeddings - starting fresh build...")

        for person_name in os.listdir(database_path):
            person_folder = os.path.join(database_path, person_name)
            if os.path.isdir(person_folder):
                embeddings = []
                image_count = 0
                for image_name in os.listdir(person_folder):
                    image_path = os.path.join(person_folder, image_name)
                    try:
                        image = Image.open(image_path).convert('RGB')
                        embedding = self.get_embedding(image)
                        if embedding is not None:
                            embeddings.append(embedding)
                            image_count += 1
                    except Exception as e:
                        print(f"Warning: Could not process image {image_path}. Error: {e}")

                if embeddings:
                    # ACCURACY IMPROVEMENT: Average multiple embeddings for more robust recognition
                    avg_embedding = torch.cat(embeddings).mean(dim=0, keepdim=True)
                    self.known_face_embeddings[person_name] = avg_embedding
                    embedding_norm = avg_embedding.norm().item()
                    print(f"  - Encoded {person_name} successfully ({image_count} image{'s' if image_count > 1 else ''} processed). Embedding norm: {embedding_norm:.3f}")

        if self.known_face_embeddings:
            print("Face database built successfully.")
        else:
            print("Warning: Face database is empty or failed to load.")

    def recognize_faces_in_video(self):
        """
        The main loop for real-time detection and recognition using YOLO and FaceNet.
        """
        cap = cv2.VideoCapture(0)
        distance_threshold = 1.0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Use YOLO to detect faces in the frame
            results = self.detector(frame)

            # Get a PIL version of the frame for cropping
            frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

            # Process YOLO's detection results
            for detection in results[0].boxes.data.tolist():
                x1, y1, x2, y2, confidence, class_id = detection

                # Crop the detected face from the PIL image
                face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))

                # Get the facial "fingerprint" for the detected face
                current_embedding = self.get_embedding(face_image)

                if current_embedding is not None:
                    min_dist = float('inf')
                    identity = "Unknown"
                    # Compare the current face with all known faces in our database
                    for name, known_embedding in self.known_face_embeddings.items():
                        dist = (current_embedding - known_embedding).norm().item()
                        if dist < min_dist:
                            min_dist = dist
                            if min_dist < distance_threshold:
                                identity = f"{name} ({min_dist:.2f})"
                            else:
                                identity = f"Unknown ({min_dist:.2f})"

                    # Draw the box and name on the original OpenCV frame
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.putText(frame, identity, (int(x1), int(y1) - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            cv2.imshow('Live Face Recognition (YOLOv8s + FaceNet)', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()


# --- THE MAIN FUNCTION to run the system ---
def main():
    """
    Initializes and runs the face recognition system.
    """
    # 1. Initialize the system
    face_system = FaceRecognitionSystem()

    # 2. Build the database of known faces from your 'database' folder
    face_system.build_database('database')

    # 3. Start the live recognition process
    print("\nStarting live face recognition. Press 'q' in the video window to quit.")
    face_system.recognize_faces_in_video()


# --- This starts the program ---
if __name__ == "__main__":
    main()