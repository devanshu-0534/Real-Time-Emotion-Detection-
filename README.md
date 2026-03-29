Video and Audio Sentiment Analysis Project Structure
==============================================

Project Tree Structure:
---------------------
project/
│
├── app.py                      # Main Flask application file
├── info.txt                    # Project information and structure (this file)
├── readme.txt                  # Basic setup instructions
│
├── processors/                 # Core processing modules
│   ├── audio_sentiment_analysis.py
│   ├── video_sentiment_analysis.py
│   ├── preprocessing_audio.py
│   ├── preprocessing_video.py
│   └── media.py
│
├── static/                     # Frontend assets
│   ├── script.js              # Client-side JavaScript
│   └── style.css              # CSS styling
│
├── templates/                  # HTML templates
│   └── index.html             # Main application page
│
└── uploads/                    # Directory for uploaded and processed files
    └── extracted/             # Extracted and processed media files

Sample Uploads Directory Structure:
--------------------------------
uploads/
├── raw/                                    # Raw uploaded files before processing
│   └── [timestamp]_[uuid]/                 # Original upload folders
│       └── original_video.mp4              # Original uploaded video
│
├── extracted/                              # Processed and analyzed files
│   ├── [timestamp]_[uuid]/                 # Session folder (e.g., 20250519_025732_e2ff4b9e)
│   │   ├── video_[uuid].mp4               # Processed video file
│   │   ├── audio_[uuid].mp3               # Extracted audio file
│   │   │
│   │   └── report/                        # Analysis reports and results
│   │       ├── preprocessing_metadata.json # Video preprocessing information
│   │       ├── preprocessed_[timestamp].mp4# Preprocessed video file
│   │       │
│   │       ├── video_report/              # Video analysis results
│   │       │   ├── emotion_timeline.png
│   │       │   ├── emotion_distribution.png
│   │       │   ├── emotion_duration.png
│   │       │   ├── sentiment_report.html
│   │       │   └── emotion_snapshots/     # Peak emotion snapshots
│   │       │
│   │       ├── audio_report/              # Audio analysis results
│   │       │   ├── sentiment_timeline.png
│   │       │   └── audio_report.html
│   │       │
│   │       ├── audio_features_[timestamp].json    # Audio analysis data
│   │       ├── preprocessing_info_[timestamp].json # Audio preprocessing info
│   │       └── preprocessed_audio_[timestamp].wav # Processed audio file
│   │
│   └── [other_session_folders]/           # Other processing sessions
│
└── temp/                                  # Temporary processing files (cleaned periodically)

File Naming Conventions:
----------------------
1. Session Folders:
   - Format: YYYYMMDD_HHMMSS_[uuid]
   - Example: 20250519_025732_e2ff4b9e

2. Media Files:
   - Video: video_[uuid].mp4
   - Audio: audio_[uuid].mp3
   - Preprocessed: preprocessed_[timestamp].mp4
   - Audio Features: audio_features_[timestamp].json

3. Report Files:
   - Metadata: preprocessing_metadata.json
   - Audio Info: preprocessing_info_[timestamp].json
   - Visualizations: [metric]_[type].png
   - Reports: [type]_report.html

Directory Structure Significance:
------------------------------
1. Two-Level Organization:
   - raw/: Preserves original uploads
   - extracted/: Contains processed results

2. Session-Based Processing:
   - Each upload gets unique timestamp + UUID
   - All processing artifacts in single session folder
   - Clear separation between different uploads

3. Report Organization:
   - Separate video and audio reports
   - JSON files for machine-readable data
   - Visual reports (PNG) for human analysis
   - HTML reports for interactive viewing

4. Data Management:
   - UUID-based file naming prevents conflicts
   - Timestamp-based organization for easy tracking
   - Separate temp directory for processing files
   - Structured report organization

Significance of Components:
-------------------------

1. Core Application Files:
-------------------------
app.py
- Main Flask application server
- Handles routing and API endpoints
- Manages file uploads and processing pipeline
- Coordinates between frontend and backend processors
- Implements WebSocket for real-time status updates

2. Processing Modules:
--------------------
video_sentiment_analysis.py
- Implements video emotion analysis using DeepFace
- Uses pre-trained models for facial emotion detection
- Processes video frames to detect 7 emotions: angry, disgust, fear, happy, sad, surprise, neutral
- Generates detailed analysis reports with graphs and statistics
- Creates emotion timeline visualization
- Captures peak emotion moments with snapshots

preprocessing_video.py
- Handles video preprocessing steps
- Implements frame extraction and standardization
- Performs face detection and alignment
- Optimizes video for emotion analysis
- Handles different video formats and resolutions

audio_sentiment_analysis.py
- Performs audio emotion analysis
- Uses speech recognition for text extraction
- Implements sentiment analysis on speech content
- Generates audio emotion reports and visualizations
- Analyzes tone and emotion in speech

preprocessing_audio.py
- Handles audio preprocessing
- Performs noise reduction and normalization
- Extracts audio from video files
- Implements audio segmentation
- Prepares audio for sentiment analysis

media.py
- Common utilities for media handling
- Manages file operations and conversions
- Implements media validation
- Handles temporary file management
- Provides progress tracking utilities

3. Frontend Components:
---------------------
static/script.js
- Implements client-side functionality
- Handles video recording and file uploads
- Manages real-time progress tracking
- Updates UI based on processing status
- Implements responsive error handling
- Controls media playback and preview

static/style.css
- Defines application styling
- Implements responsive design
- Styles progress indicators and animations
- Defines layout and visual components
- Ensures cross-browser compatibility

templates/index.html
- Main application interface
- Implements video recording interface
- Provides file upload functionality
- Displays processing progress
- Shows analysis results and reports

4. Data Storage:
--------------
uploads/
- Stores uploaded media files
- Contains processed results
- Maintains session-specific folders
- Stores analysis reports and visualizations
- Manages temporary processing files

Technical Specifications:
-----------------------
1. Models and Technologies:
- DeepFace for facial emotion detection
- OpenCV for video processing
- TensorFlow/Keras for deep learning models
- Flask for web server
- WebSocket for real-time updates
- MediaRecorder API for video capture
- Chart.js for data visualization

2. Supported Features:
- Real-time video recording
- File upload functionality
- Multi-step processing pipeline
- Progress tracking and status updates
- Comprehensive emotion analysis
- Detailed report generation
- Interactive visualizations
- Error handling and recovery

3. Processing Pipeline:
- Video preprocessing
- Video emotion analysis
- Audio preprocessing
- Audio sentiment analysis
- Report generation
- Results visualization

4. Output Formats:
- JSON analysis results
- HTML reports
- PNG visualizations
- Emotion timeline graphs
- Peak emotion snapshots
- Statistical summaries 
