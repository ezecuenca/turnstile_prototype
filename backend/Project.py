import cv2
import os
import torch
from PIL import Image
from ultralytics import YOLO
from facenet_pytorch import InceptionResnetV1  # We need this for the recognizer
from torchvision import transforms  # Needed for image pre-processing


# --- The Complete Face Recognition System Class ---
# --- The Complete Face Recognition System Class ---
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

        self.known_face_embeddings = {}
        self.known_face_names = []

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

        for person_name in os.listdir(database_path):
            person_folder = os.path.join(database_path, person_name)
            if os.path.isdir(person_folder):
                embeddings = []
                for image_name in os.listdir(person_folder):
                    image_path = os.path.join(person_folder, image_name)
                    try:
                        image = Image.open(image_path).convert('RGB')
                        embedding = self.get_embedding(image)
                        if embedding is not None:
                            embeddings.append(embedding)
                    except Exception as e:
                        print(f"Warning: Could not process image {image_path}. Error: {e}")

                if embeddings:
                    avg_embedding = torch.cat(embeddings).mean(dim=0, keepdim=True)
                    self.known_face_embeddings[person_name] = avg_embedding
                    print(f"  - Encoded {person_name} successfully.")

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