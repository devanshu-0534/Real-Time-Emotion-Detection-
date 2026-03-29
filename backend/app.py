# File: project/app.py
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import subprocess
import logging
from pathlib import Path
from processors.media import save_uploaded_file, save_recorded_media
import glob
import base64

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Ensure upload directories exist
base_dir = Path(__file__).parent
uploads_dir = base_dir / 'uploads'
raw_dir = uploads_dir / 'raw'
extracted_dir = uploads_dir / 'extracted'

os.makedirs(raw_dir, exist_ok=True)
os.makedirs(extracted_dir, exist_ok=True)

# Configure static file serving
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching for development
app.static_folder = str(uploads_dir)  # Set the static folder to uploads directory
app.static_url_path = '/uploads'  # URL prefix for static files

def get_current_step_status(session_folder):
    """
    Get the current status of each processing step
    """
    session_path = extracted_dir / session_folder
    report_dir = session_path / 'report'
    
    if not report_dir.exists():
        return {
            'video_preprocessing': False,
            'video_analysis': False,
            'audio_preprocessing': False,
            'audio_analysis': False
        }
    
    # Check each step's status files
    status = {
        'video_preprocessing': os.path.exists(report_dir / 'preprocessing_metadata.json'),
        'video_analysis': os.path.exists(report_dir / 'video_report'),
        'audio_preprocessing': bool(list(report_dir.glob('preprocessing_info_*.json'))),
        'audio_analysis': os.path.exists(report_dir / 'audio_report')
    }
    
    return status

def run_analysis_pipeline(session_folder):
    """
    Run the complete analysis pipeline in sequence
    """
    base_dir = Path(__file__).parent
    processors_dir = base_dir / 'processors'
    session_path = extracted_dir / session_folder
    report_dir = session_path / 'report'
    
    # Create report directory if it doesn't exist
    os.makedirs(report_dir, exist_ok=True)
    
    pipeline_steps = [
        {
            'name': 'Video Preprocessing',
            'script': 'preprocessing_video.py',
            'status': None,
            'error': None
        },
        {
            'name': 'Video Analysis',
            'script': 'video_sentiment_analysis.py',
            'status': None,
            'error': None
        },
        {
            'name': 'Audio Preprocessing',
            'script': 'preprocessing_audio.py',
            'status': None,
            'error': None
        },
        {
            'name': 'Audio Analysis',
            'script': 'audio_sentiment_analysis.py',
            'status': None,
            'error': None
        }
    ]
    
    for step in pipeline_steps:
        try:
            script_path = processors_dir / step['script']
            logger.info(f"Running {step['name']}...")
            
            # Run the script with session folder as argument
            process = subprocess.run(
                ['python', str(script_path), session_folder],
                capture_output=True,
                text=True,
                check=True
            )
            
            step['status'] = 'success'
            logger.info(f"{step['name']} completed successfully")
            
        except subprocess.CalledProcessError as e:
            step['status'] = 'error'
            error_msg = f"Error in {step['name']}: {e.stderr}"
            step['error'] = error_msg
            logger.error(error_msg)
            return {
                'session_folder': session_folder,
                'steps': pipeline_steps,
                'error': error_msg
            }
            
        except Exception as e:
            step['status'] = 'error'
            error_msg = f"Error in {step['name']}: {str(e)}"
            step['error'] = error_msg
            logger.error(error_msg)
            return {
                'session_folder': session_folder,
                'steps': pipeline_steps,
                'error': error_msg
            }
    
    return {
        'session_folder': session_folder,
        'steps': pipeline_steps
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        # Check if file is present in the request
        if 'file' not in request.files:
            logger.error("No file part in the request")
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            logger.error("No selected file")
            return jsonify({'error': 'No selected file'}), 400
        
        logger.info(f"Processing uploaded file: {file.filename}")
        
        # Save the uploaded file and get session folder
        filename, session_folder = save_uploaded_file(file)
        logger.info(f"File saved successfully. Session folder: {session_folder}")
        
        return jsonify({
            'message': 'File uploaded successfully', 
            'filename': filename,
            'session_folder': session_folder
        }), 200
    
    except ValueError as e:
        error_msg = str(e)
        logger.error(f"Validation error: {error_msg}")
        return jsonify({'error': error_msg}), 400
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Unexpected error: {error_msg}")
        return jsonify({'error': error_msg}), 500

@app.route('/start-processing/<session_folder>', methods=['POST'])
def start_processing(session_folder):
    try:
        # Check if the session folder exists
        session_path = extracted_dir / session_folder
        if not session_path.exists():
            logger.error(f"Session folder not found: {session_folder}")
            return jsonify({'error': 'Session not found'}), 404

        # Run the analysis pipeline
        pipeline_results = run_analysis_pipeline(session_folder)
        
        return jsonify({
            'message': 'Processing started successfully',
            'pipeline_results': pipeline_results
        }), 200
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error starting processing: {error_msg}")
        return jsonify({'error': error_msg}), 500

@app.route('/save-recording', methods=['POST'])
def save_recording():
    try:
        # Get the recorded blob
        media_blob = request.files.get('media')
        
        if not media_blob:
            logger.error("No media received in the request")
            return jsonify({'error': 'No media received'}), 400
        
        logger.info("Processing recorded media")
        
        # Save the recorded media and get session folder
        filename, session_folder = save_recorded_media(media_blob)
        logger.info(f"Recording saved successfully. Session folder: {session_folder}")
        
        # Run the analysis pipeline
        pipeline_results = run_analysis_pipeline(session_folder)
        
        return jsonify({
            'message': 'Recording processed successfully', 
            'filename': filename,
            'pipeline_results': pipeline_results
        }), 200
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error processing recording: {error_msg}")
        return jsonify({'error': error_msg}), 500

@app.route('/analysis-status/<session_folder>', methods=['GET'])
def get_analysis_status(session_folder):
    """
    Get the status of analysis for a specific session
    """
    try:
        # Check if the session folder exists
        session_path = extracted_dir / session_folder
        if not session_path.exists():
            logger.error(f"Session folder not found: {session_folder}")
            return jsonify({'error': 'Session not found'}), 404
        
        # Get current step status
        status = get_current_step_status(session_folder)
        
        # Check for errors
        error_file = session_path / 'report' / 'error.txt'
        error_message = None
        if error_file.exists():
            with open(error_file, 'r') as f:
                error_message = f.read().strip()
        
        # Determine overall status
        if error_message:
            overall_status = 'error'
        elif all(status.values()):
            overall_status = 'completed'
        elif any(status.values()):
            overall_status = 'processing'
        else:
            overall_status = 'pending'
            
        logger.info(f"Status for session {session_folder}:")
        for step, completed in status.items():
            logger.info(f"  {step}: {'completed' if completed else 'pending'}")
        
        response = {
            'status': overall_status,
            'details': status
        }
        
        if error_message:
            response['error'] = error_message
            
        return jsonify(response), 200
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error checking analysis status: {error_msg}")
        return jsonify({
            'status': 'error',
            'error': error_msg
        }), 500

def read_json_file(file_path):
    """Helper function to read JSON files"""
    try:
        with open(file_path, 'r') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading JSON file {file_path}: {str(e)}")
        return None

def encode_image(image_path):
    """Helper function to encode image files to base64"""
    try:
        with open(image_path, 'rb') as f:
            encoded = base64.b64encode(f.read()).decode('utf-8')
            return encoded
    except Exception as e:
        logger.error(f"Error encoding image {image_path}: {str(e)}")
        return None

@app.route('/analysis-report/<session_folder>', methods=['GET'])
def get_analysis_report(session_folder):
    """
    Get the complete analysis report including JSON data and images
    """
    try:
        session_path = extracted_dir / session_folder
        report_dir = session_path / 'report'
        
        logger.info(f"Fetching report for session: {session_folder}")
        logger.info(f"Report directory: {report_dir}")
        
        if not report_dir.exists():
            logger.error(f"Report directory not found: {report_dir}")
            return jsonify({'error': 'Report not found'}), 404

        # Check if processing is complete
        status = get_current_step_status(session_folder)
        if not all(status.values()):
            logger.error(f"Analysis not complete for session: {session_folder}")
            return jsonify({'error': 'Analysis not complete'}), 400

        try:
            # Initialize report data structure
            report_data = {
                'video': {
                    'summary': None,
                    'full_analysis': None,
                    'images': {
                        'emotion_distribution': None,
                        'emotion_timeline': None,
                        'emotion_duration': None
                    }
                },
                'audio': {
                    'summary': None,
                    'full_analysis': None,
                    'images': {
                        'emotion_distribution': None,
                        'emotion_timeline': None,
                        'emotion_duration': None
                    }
                }
            }

            # Process video report
            video_report_dir = report_dir / 'video_report'
            if video_report_dir.exists():
                # Read JSON files
                summary_path = video_report_dir / 'sentiment_summary.json'
                full_analysis_path = video_report_dir / 'full_analysis_results.json'
                
                report_data['video']['summary'] = read_json_file(summary_path)
                report_data['video']['full_analysis'] = read_json_file(full_analysis_path)

                # Read images
                for image_name in ['emotion_distribution.png', 'emotion_timeline.png', 'emotion_duration.png']:
                    image_path = video_report_dir / image_name
                    if image_path.exists():
                        key = image_name.replace('.png', '')
                        report_data['video']['images'][key] = encode_image(image_path)

            # Process audio report
            audio_report_dir = report_dir / 'audio_report'
            if audio_report_dir.exists():
                # Read JSON files
                summary_path = audio_report_dir / 'sentiment_summary.json'
                full_analysis_path = audio_report_dir / 'full_analysis_results.json'
                
                report_data['audio']['summary'] = read_json_file(summary_path)
                report_data['audio']['full_analysis'] = read_json_file(full_analysis_path)

                # Read images
                for image_name in ['emotion_distribution.png', 'emotion_timeline.png', 'emotion_duration.png']:
                    image_path = audio_report_dir / image_name
                    if image_path.exists():
                        key = image_name.replace('.png', '')
                        report_data['audio']['images'][key] = encode_image(image_path)

            if (not report_data['video']['summary'] and not report_data['audio']['summary']):
                logger.error("No report data found")
                return jsonify({'error': 'No report data found'}), 404

            return jsonify(report_data), 200

        except Exception as e:
            logger.error(f"Error reading report files: {str(e)}")
            return jsonify({'error': f'Error reading report files: {str(e)}'}), 500

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error retrieving analysis report: {error_msg}")
        return jsonify({'error': error_msg}), 500

@app.route('/report-image/<session_folder>/<report_type>/<image_name>', methods=['GET'])
def get_report_image(session_folder, report_type, image_name):
    """
    Serve report images directly
    """
    try:
        session_path = extracted_dir / session_folder
        image_path = session_path / 'report' / f'{report_type}_report' / f'{image_name}.png'
        
        if not image_path.exists():
            return jsonify({'error': 'Image not found'}), 404
            
        return send_file(image_path, mimetype='image/png')
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error serving image: {error_msg}")
        return jsonify({'error': error_msg}), 500

@app.route('/uploads/extracted/<path:filename>')
def serve_report(filename):
    """Serve files from the uploads/extracted directory"""
    try:
        return send_from_directory(extracted_dir, filename)
    except Exception as e:
        logger.error(f"Error serving file {filename}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """Serve files from the uploads directory"""
    try:
        logger.info(f"Attempting to serve file: {filename}")
        return send_from_directory(uploads_dir, filename)
    except Exception as e:
        logger.error(f"Error serving file {filename}: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)