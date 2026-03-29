import os
import cv2
import numpy as np
import datetime
import uuid
from pathlib import Path
import json
import logging
import re

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VideoPreprocessor:
    def __init__(self, project_root=None):
        """Initialize the video preprocessor with project root path."""
        # Get root directory of the project dynamically
        self.project_root = Path(__file__).resolve().parent.parent  # goes from processors/ to project/

        # Define directories from project root
        self.uploads_dir = self.project_root / "uploads"
        self.raw_dir = self.uploads_dir / "raw"
        self.extracted_dir = self.uploads_dir / "extracted"

        # Create directories if they don't exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.extracted_dir.mkdir(parents=True, exist_ok=True)

        logging.info(f"Raw dir: {self.raw_dir}")
        logging.info(f"Extracted dir: {self.extracted_dir}")
    
    def find_latest_session_folder(self):
        """Find the latest session folder in extracted directory based on timestamp."""
        if not self.extracted_dir.exists():
            logger.error(f"Extracted directory not found: {self.extracted_dir}")
            return None
        
        # Get all session folders with timestamp pattern (YYYYMMDD_HHMMSS_*)
        session_folders = []
        
        for item in self.extracted_dir.iterdir():
            if item.is_dir() and re.match(r"\d{8}_\d{6}_[a-zA-Z0-9]+", item.name):
                session_folders.append(item)
        
        if not session_folders:
            logger.error("No valid session folders found in extracted directory")
            return None
        
        # Sort folders by name (which contains timestamp) to find the latest
        latest_folder = max(session_folders, key=lambda x: x.name)
        logger.info(f"Latest session folder found: {latest_folder}")
        
        return latest_folder
    
    def find_latest_video(self):
        """Find the latest video in the latest session folder or raw directory."""
        # First check the latest session folder for MP4 files
        latest_session = self.find_latest_session_folder()
        
        if latest_session:
            # Look for video files in the session folder
            video_files = list(latest_session.glob("*.mp4"))
            
            if video_files:
                latest_video = max(video_files, key=os.path.getctime)
                logger.info(f"Latest video found in session folder: {latest_video}")
                return latest_video
        
        # If no video found in session folder, check raw directory
        if not self.raw_dir.exists():
            logger.error(f"Raw directory not found: {self.raw_dir}")
            return None
        
        # Check for .webm files in raw directory
        webm_files = list(self.raw_dir.glob("*.webm"))
        
        if not webm_files:
            logger.error("No webm files found in raw directory")
            return None
        
        # Sort by creation time (most recent first)
        latest_video = max(webm_files, key=os.path.getctime)
        logger.info(f"Latest video found in raw directory: {latest_video}")
        
        return latest_video
    
    def create_report_folder(self, session_folder):
        """Create a report folder inside the session folder."""
        report_folder = session_folder / "report"
        report_folder.mkdir(exist_ok=True)
        logger.info(f"Created report folder: {report_folder}")
        return report_folder
    
    def preprocess_video(self, video_path):
        """
        Preprocess the video for better sentiment analysis accuracy.
        
        Preprocessing steps:
        1. Face detection and cropping
        2. Frame normalization
        3. Noise reduction
        4. Resize to standard dimensions
        5. Brightness and contrast adjustment
        """
        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return None
        
        logger.info(f"Preprocessing video: {video_path}")
        
        try:
            # Open the video file
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                logger.error(f"Error opening video file: {video_path}")
                return None
            
            # Get video properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            logger.info(f"Video properties - Width: {width}, Height: {height}, FPS: {fps}, Frames: {frame_count}")
            
            # Create output video path for preprocessed video
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"preprocessed_{timestamp}.mp4"
            
            # Get the latest session folder to save the preprocessed video
            latest_session = self.find_latest_session_folder()
            if latest_session is None:
                logger.error("Could not find latest session folder, saving to raw directory")
                output_path = self.raw_dir / output_filename
            else:
                # Create report folder and save there
                report_folder = self.create_report_folder(latest_session)
                output_path = report_folder / output_filename
            
            # Define codec and create VideoWriter object
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
            
            # Face detector for cropping faces
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Process the video frame by frame
            frames_processed = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Step 1: Improve brightness and contrast
                alpha = 1.2  # Contrast control (1.0 means no change)
                beta = 10    # Brightness control (0 means no change)
                frame = cv2.convertScaleAbs(frame, alpha=alpha, beta=beta)
                
                # Step 2: Noise reduction with Gaussian blur
                frame = cv2.GaussianBlur(frame, (5, 5), 0)
                
                # Step 3: Face detection for focusing on facial expressions
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                # If faces detected, draw rectangle around the face
                for (x, y, w, h) in faces:
                    # Expand the face region slightly
                    expansion_factor = 0.2
                    x_expanded = max(0, int(x - w * expansion_factor))
                    y_expanded = max(0, int(y - h * expansion_factor))
                    w_expanded = min(width - x_expanded, int(w * (1 + 2 * expansion_factor)))
                    h_expanded = min(height - y_expanded, int(h * (1 + 2 * expansion_factor)))
                    
                    # Draw rectangle around the face
                    cv2.rectangle(frame, (x_expanded, y_expanded), 
                                 (x_expanded + w_expanded, y_expanded + h_expanded), 
                                 (255, 0, 0), 2)
                
                # Step 4: Color correction
                # Convert to LAB color space
                lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
                # Split channels
                l, a, b = cv2.split(lab)
                # Apply CLAHE to L-channel
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                cl = clahe.apply(l)
                # Merge back
                merged = cv2.merge([cl, a, b])
                # Convert back to BGR
                frame = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
                
                # Write the frame to output video
                out.write(frame)
                frames_processed += 1
                
                # Log progress for every 100 frames
                if frames_processed % 100 == 0:
                    logger.info(f"Processed {frames_processed}/{frame_count} frames ({int(frames_processed/frame_count*100)}%)")
            
            # Release video objects
            cap.release()
            out.release()
            
            logger.info(f"Video preprocessing completed. Output saved to {output_path}")
            
            # Return the path to the preprocessed video
            return output_path
            
        except Exception as e:
            logger.error(f"Error preprocessing video: {str(e)}")
            return None

def main():
    """Main function to preprocess the latest video."""
    try:
        preprocessor = VideoPreprocessor()
        
        # Find the latest video
        latest_video = preprocessor.find_latest_video()
        if latest_video is None:
            logger.error("No video found for preprocessing")
            return
        
        # Preprocess the video
        preprocessed_video = preprocessor.preprocess_video(latest_video)
        if preprocessed_video is None:
            logger.error("Video preprocessing failed")
            return
        
        logger.info(f"Successfully preprocessed video: {preprocessed_video}")
        
        # Create metadata about the preprocessing
        metadata = {
            "original_video": str(latest_video),
            "preprocessed_video": str(preprocessed_video),
            "preprocessing_timestamp": datetime.datetime.now().isoformat(),
            "preprocessing_steps": [
                "Brightness and contrast adjustment",
                "Noise reduction",
                "Face detection and highlighting",
                "Color correction with CLAHE"
            ]
        }
        
        # Save metadata to the report folder
        latest_session = preprocessor.find_latest_session_folder()
        if latest_session:
            report_folder = preprocessor.create_report_folder(latest_session)
            metadata_path = report_folder / "preprocessing_metadata.json"
            
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=4)
            
            logger.info(f"Metadata saved to {metadata_path}")
        
    except Exception as e:
        logger.error(f"Error in main function: {str(e)}")

if __name__ == "__main__":
    main()