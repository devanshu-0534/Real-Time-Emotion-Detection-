# File: project/processors/media.py
import os
import uuid
import subprocess
import datetime

def create_session_folder():
    """
    Create a unique session folder based on timestamp and UUID
    
    :return: Session folder name
    """
    # Create a timestamp for folder naming
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    session_folder = f"{timestamp}_{unique_id}"
    
    # Create all required directories
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    extracted_dir = os.path.join(base_dir, 'uploads', 'extracted', session_folder)
    report_dir = os.path.join(extracted_dir, 'report')
    
    # Create all necessary directories
    os.makedirs(extracted_dir, exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)
    
    return session_folder

def extract_media(input_path, session_folder):
    """
    Extract audio and video separately from a video file
    
    :param input_path: Path to the input video file
    :param session_folder: Session folder to save extracted files
    :return: Dict with paths to extracted files
    """
    try:
        # Check if ffmpeg is available
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("FFMPEG is not installed or not in system PATH. Please install FFMPEG to process media files.")
        
        # Set up output directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        extract_dir = os.path.join(base_dir, 'uploads', 'extracted', session_folder)
        os.makedirs(extract_dir, exist_ok=True)
        
        # Generate unique filenames
        audio_filename = f"audio_{uuid.uuid4()}.mp3"
        video_filename = f"video_{uuid.uuid4()}.mp4"
        
        audio_output_path = os.path.join(extract_dir, audio_filename)
        video_output_path = os.path.join(extract_dir, video_filename)
        
        # Extract audio using ffmpeg
        subprocess.run([
            'ffmpeg', 
            '-i', input_path, 
            '-vn',  # Disable video
            '-acodec', 'libmp3lame',  # Use MP3 codec
            '-q:a', '2',  # High quality audio
            audio_output_path
        ], check=True, capture_output=True)
        
        # Extract video without audio
        subprocess.run([
            'ffmpeg',
            '-i', input_path,
            '-an',  # Disable audio
            '-c:v', 'copy',  # Copy the video codec
            video_output_path
        ], check=True, capture_output=True)
        
        return {
            'audio': audio_output_path,
            'video': video_output_path
        }
    except subprocess.CalledProcessError as e:
        print(f"Error extracting media: {e}")
        if e.stderr:
            print(f"FFMPEG error output: {e.stderr.decode()}")
        raise RuntimeError(f"Failed to process media file: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise

def save_uploaded_file(file):
    """
    Save an uploaded file and extract its audio and video components
    
    :param file: File object from Flask request
    :return: Tuple with generated filename and session folder
    """
    try:
        # Create a session folder
        session_folder = create_session_folder()
        
        # Get absolute paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        upload_dir = os.path.join(base_dir, 'uploads', 'raw')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_ext = os.path.splitext(file.filename)[1].lower()
        if not file_ext in ['.mp4', '.avi', '.mov', '.webm']:
            raise ValueError("Unsupported file format. Please upload a video file (mp4, avi, mov, or webm).")
            
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save the original file
        file.save(file_path)
        
        # Extract audio and video
        extract_media(file_path, session_folder)
        
        return unique_filename, session_folder
        
    except Exception as e:
        print(f"Error in save_uploaded_file: {e}")
        raise

def save_recorded_media(media_blob):
    """
    Save a recorded media blob and extract its audio and video components
    
    :param media_blob: Media blob from Flask request
    :return: Tuple with generated filename and session folder
    """
    try:
        # Create a session folder
        session_folder = create_session_folder()
        
        # Get absolute paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        upload_dir = os.path.join(base_dir, 'uploads', 'raw')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_ext = '.webm'  # WebRTC recordings are typically in WebM format
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save the original file
        media_blob.save(file_path)
        
        # Extract audio and video
        extract_media(file_path, session_folder)
        
        return unique_filename, session_folder
        
    except Exception as e:
        print(f"Error in save_recorded_media: {e}")
        raise