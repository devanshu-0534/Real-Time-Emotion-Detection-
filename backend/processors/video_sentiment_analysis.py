import os
import json
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import time
import tensorflow as tf
from tensorflow.keras.models import load_model
from deepface import DeepFace
import subprocess
import shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

class VideoSentimentAnalyzer:
    """
    A class to analyze sentiments from preprocessed videos and generate reports.
    """
    
    # Emotion categories
    EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    
    def __init__(self, base_dir):
        """
        Initialize the VideoSentimentAnalyzer.
        
        Args:
            base_dir (str): Base directory of the project
        """
        self.base_dir = Path(base_dir)
        self.uploads_dir = self.base_dir / 'uploads'
        self.extracted_dir = self.uploads_dir / 'extracted'
        self.emotion_peaks = {emotion: {'score': 0, 'frame': None, 'time': 0} for emotion in self.EMOTIONS}
        
    def get_latest_upload(self):
        """
        Find the latest upload folder based on its name (which includes a timestamp).
        
        Returns:
            Path: Path to the latest upload folder
        """
        # Get all immediate subdirectories in the extracted dir
        upload_folders = [d for d in self.extracted_dir.iterdir() if d.is_dir()]
        
        # Sort by folder name (which contains timestamp)
        upload_folders.sort(key=lambda x: x.name, reverse=True)
        
        if not upload_folders:
            raise ValueError("No upload folders found")
        
        return upload_folders[0]
        
    def find_preprocessed_video(self, upload_folder):
        """
        Find the preprocessed video in the upload folder.
        
        Args:
            upload_folder (Path): Path to the upload folder
            
        Returns:
            tuple: (Path to preprocessed video, Path to metadata file)
        """
        # Look for report directory
        report_dir = upload_folder / 'report'
        if not report_dir.exists():
            raise ValueError(f"Report directory not found in {upload_folder}. Please ensure video preprocessing is completed first.")
        
        # Find metadata file first to get the exact preprocessed video path
        metadata_files = list(report_dir.glob('*preprocessing_metadata.json'))
        metadata_file = metadata_files[0] if metadata_files else None
        
        if metadata_file:
            # Read metadata to get preprocessed video path
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
                
            preprocessed_video_path = Path(metadata['preprocessed_video'])
            preprocessing_steps = metadata['preprocessing_steps']
        else:
            # If no metadata, look for preprocessed video directly
            preprocessed_videos = list(report_dir.glob('preprocessed_*.mp4'))
            if not preprocessed_videos:
                raise ValueError(f"No preprocessed video found in {report_dir}. Please ensure video preprocessing is completed first.")
            preprocessed_video_path = preprocessed_videos[0]
            preprocessing_steps = ["Unknown - metadata file not found"]
            
        # Verify preprocessed video exists
        if not preprocessed_video_path.exists():
            raise ValueError(f"Preprocessed video not found at {preprocessed_video_path}. Please ensure video preprocessing is completed first.")
            
        print(f"Using preprocessed video: {preprocessed_video_path}")
        print(f"Preprocessing steps applied: {', '.join(preprocessing_steps)}")
        
        return preprocessed_video_path, metadata_file
    
    def analyze_video_sentiment(self, video_path, sampling_rate=1):
        """
        Analyze sentiment from a video.
        
        Args:
            video_path (Path): Path to the video file
            sampling_rate (int): Sample every N frames
            
        Returns:
            dict: Sentiment analysis results
        """
        print(f"Analyzing video sentiment: {video_path}")
        
        # Open the video
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps
        
        print(f"Video properties: FPS={fps}, Frames={frame_count}, Duration={duration}s")
        
        # Initialize results storage
        results = []
        emotion_snapshots = {}  # Store frames with peak emotions
        # Reset emotion peaks for new analysis
        self.emotion_peaks = {emotion: {'score': 0, 'frame': None, 'time': 0} for emotion in self.EMOTIONS}
        
        frame_idx = 0
        start_time = time.time()
        
        while cap.isOpened():
            ret, frame = cap.read()
            
            if not ret:
                break
                
            # Process every Nth frame for efficiency
            if frame_idx % sampling_rate == 0:
                # Calculate timestamp for this frame
                timestamp = frame_idx / fps
                
                try:
                    # Analyze frame with DeepFace
                    analysis = DeepFace.analyze(
                        img_path=frame,
                        actions=['emotion'],
                        enforce_detection=False,
                        detector_backend='opencv'
                    )
                    
                    # Extract emotions from results
                    if isinstance(analysis, list):
                        analysis = analysis[0]  # Take first face if multiple detected
                    
                    emotions = analysis['emotion']
                    dominant_emotion = analysis['dominant_emotion']
                    
                    # Store results
                    result = {
                        'frame': frame_idx,
                        'timestamp': timestamp,
                        'emotions': emotions,
                        'dominant_emotion': dominant_emotion
                    }
                    results.append(result)
                    
                    # Check if this is a peak emotion
                    for emotion in self.EMOTIONS:
                        if emotion in emotions and emotions[emotion] > self.emotion_peaks[emotion]['score']:
                            self.emotion_peaks[emotion]['score'] = emotions[emotion]
                            self.emotion_peaks[emotion]['frame'] = frame.copy()
                            self.emotion_peaks[emotion]['time'] = timestamp
                    
                    # Progress update every 100 processed frames
                    if len(results) % 20 == 0:
                        elapsed = time.time() - start_time
                        frames_processed = len(results) * sampling_rate
                        progress = frames_processed / frame_count * 100
                        print(f"Progress: {progress:.1f}% ({frames_processed}/{frame_count} frames, {elapsed:.1f}s elapsed)")
                
                except Exception as e:
                    print(f"Error processing frame {frame_idx}: {e}")
            
            frame_idx += 1
            
        cap.release()
        
        # Compile final analysis results
        analysis_results = {
            'video_path': str(video_path),
            'duration': duration,
            'frames_analyzed': len(results),
            'sampling_rate': sampling_rate,
            'emotion_data': results,
            'emotion_peaks': {
                emotion: {
                    'score': info['score'],
                    'time': info['time']
                } for emotion, info in self.emotion_peaks.items() if info['score'] > 0
            }
        }
        
        return analysis_results
    
    def generate_report(self, analysis_results, output_dir):
        """
        Generate visualization reports from the analysis results.
        
        Args:
            analysis_results (dict): Results from analyze_video_sentiment
            output_dir (Path): Directory to save the reports
            
        Returns:
            dict: Paths to the generated report files
        """
        # Create video_report directory under the output_dir
        video_report_dir = output_dir / 'video_report'
        os.makedirs(video_report_dir, exist_ok=True)
        
        # Also ensure the main output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Create snapshots directory
        snapshots_dir = video_report_dir / 'emotion_snapshots'
        os.makedirs(snapshots_dir, exist_ok=True)
        
        # Extract emotion data for visualization
        emotion_data = analysis_results['emotion_data']
        
        # Create DataFrame for analysis
        df = pd.DataFrame(emotion_data)
        
        # Create dictionary to store report paths
        report_files = {}
        
        # 2. Generate overall sentiment summary
        summary = {
            'video_duration': analysis_results['duration'],
            'dominant_emotions': {},
            'emotion_stats': {}
        }
        
        # Count occurrences of each dominant emotion
        dominant_counts = df['dominant_emotion'].value_counts().to_dict()
        total_frames = len(df)
        
        for emotion, count in dominant_counts.items():
            percentage = (count / total_frames) * 100
            summary['dominant_emotions'][emotion] = {
                'frames': int(count),
                'percentage': percentage,
                'duration': (count / total_frames) * analysis_results['duration']
            }
        
        # Calculate avg/min/max for each emotion
        for emotion in self.EMOTIONS:
            if any(emotion in result['emotions'] for result in emotion_data):
                values = [result['emotions'].get(emotion, 0) for result in emotion_data]
                summary['emotion_stats'][emotion] = {
                    'min': min(values),
                    'max': max(values),
                    'avg': sum(values) / len(values),
                    'peak_time': analysis_results['emotion_peaks'].get(emotion, {}).get('time', 0)
                }
        
        # Save summary to JSON
        summary_path = video_report_dir / 'sentiment_summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=4)
        report_files['summary'] = str(summary_path)
        
        # 3. Generate emotion timeline chart
        plt.figure(figsize=(12, 6))
        
        # Extract timestamps and emotion values
        timestamps = [result['timestamp'] for result in emotion_data]
        
        # Plot each emotion as a line
        for emotion in self.EMOTIONS:
            if emotion in summary['emotion_stats']:
                values = [result['emotions'].get(emotion, 0) for result in emotion_data]
                plt.plot(timestamps, values, label=emotion)
        
        plt.xlabel('Time (seconds)')
        plt.ylabel('Emotion Score')
        plt.title('Emotion Analysis Over Time')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save timeline chart
        timeline_path = video_report_dir / 'emotion_timeline.png'
        plt.savefig(timeline_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['timeline'] = str(timeline_path)
        
        # 4. Generate emotion distribution pie chart
        plt.figure(figsize=(10, 10))
        
        # Use the dominant emotion counts for the pie chart
        labels = list(dominant_counts.keys())
        sizes = list(dominant_counts.values())
        
        # Sort by size for better visualization
        sorted_data = sorted(zip(labels, sizes), key=lambda x: x[1], reverse=True)
        labels, sizes = zip(*sorted_data)
        
        # Create a colorful pie chart
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, shadow=True)
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
        plt.title('Distribution of Dominant Emotions')
        
        # Save pie chart
        pie_path = video_report_dir / 'emotion_distribution.png'
        plt.savefig(pie_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['distribution'] = str(pie_path)
        
        # 5. Generate emotion duration bar chart
        plt.figure(figsize=(10, 6))
        
        # Extract emotions and their durations
        emotions = list(summary['dominant_emotions'].keys())
        durations = [info['duration'] for info in summary['dominant_emotions'].values()]
        
        # Sort by duration
        sorted_data = sorted(zip(emotions, durations), key=lambda x: x[1], reverse=True)
        emotions, durations = zip(*sorted_data)
        
        # Create bar chart
        bars = plt.bar(emotions, durations)
        
        # Add value labels on top of the bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}s',
                    ha='center', va='bottom', rotation=0)
        
        plt.xlabel('Emotion')
        plt.ylabel('Duration (seconds)')
        plt.title('Duration of Each Dominant Emotion')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Save duration chart
        duration_path = video_report_dir / 'emotion_duration.png'
        plt.savefig(duration_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['duration'] = str(duration_path)
        
        # Save peak emotion snapshots
        for emotion, info in analysis_results['emotion_peaks'].items():
            if info['score'] > 0:
                # Get the frame from the original peaks dictionary
                frame = self.emotion_peaks[emotion]['frame']
                if frame is not None:
                    snapshot_path = snapshots_dir / f"peak_{emotion}_{info['time']:.2f}s.jpg"
                    cv2.imwrite(str(snapshot_path), frame)
                    analysis_results['emotion_peaks'][emotion]['snapshot'] = str(snapshot_path)
        
        # 6. Generate HTML report
        html_report = self._generate_html_report(analysis_results, summary, report_files, video_report_dir)
        html_path = video_report_dir / 'sentiment_report.html'
        
        with open(html_path, 'w') as f:
            f.write(html_report)
        
        report_files['html'] = str(html_path)
        
        # 7. Save full analysis results
        full_results_path = video_report_dir / 'full_analysis_results.json'
        
        # Clean up the analysis results to make it JSON serializable
        # Remove any non-serializable objects like frames
        serializable_results = {
            'video_path': analysis_results['video_path'],
            'duration': analysis_results['duration'],
            'frames_analyzed': analysis_results['frames_analyzed'],
            'sampling_rate': analysis_results['sampling_rate'],
            'emotion_peaks': analysis_results['emotion_peaks'],
            # Simplify the emotion_data to make it smaller
            'emotion_data': [
                {
                    'frame': result['frame'],
                    'timestamp': result['timestamp'],
                    'dominant_emotion': result['dominant_emotion'],
                    'emotions': result['emotions']
                }
                for result in analysis_results['emotion_data']
            ]
        }
        
        with open(full_results_path, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        report_files['full_results'] = str(full_results_path)
        
        return report_files
    
    def _generate_html_report(self, analysis_results, summary, report_files, video_report_dir):
        """
        Generate a comprehensive HTML report.
        
        Args:
            analysis_results (dict): Analysis results
            summary (dict): Summary data
            report_files (dict): Paths to report files
            video_report_dir (Path): Path to the video report directory
            
        Returns:
            str: HTML content
        """
        # Get relative paths for images (within the video_report directory)
        timeline_img = 'emotion_timeline.png'
        distribution_img = 'emotion_distribution.png'
        duration_img = 'emotion_duration.png'
        
        # Extract data for display
        video_name = os.path.basename(analysis_results['video_path'])
        video_duration = f"{summary['video_duration']:.2f} seconds"
        
        # Get top 3 emotions
        top_emotions = sorted(
            summary['dominant_emotions'].items(),
            key=lambda x: x[1]['percentage'],
            reverse=True
        )[:3]
        
        top_emotions_html = ""
        for emotion, data in top_emotions:
            top_emotions_html += f"""
            <div class="emotion-card">
                <h3>{emotion.capitalize()}</h3>
                <p>{data['percentage']:.1f}% of video</p>
                <p>{data['duration']:.2f} seconds</p>
            </div>
            """
        
        # Create snapshot gallery HTML
        snapshot_gallery = ""
        snapshots_dir = video_report_dir / 'emotion_snapshots'
        
        if os.path.exists(snapshots_dir):
            snapshot_gallery = "<h2>Emotional Highlights</h2><div class='snapshot-gallery'>"
            
            for emotion, data in analysis_results['emotion_peaks'].items():
                if 'snapshot' in data:
                    snapshot_path = os.path.basename(data['snapshot'])
                    snapshot_gallery += f"""
                    <div class='snapshot-card'>
                        <img src='emotion_snapshots/{snapshot_path}' alt='Peak {emotion}'>
                        <div class='snapshot-caption'>
                            <p><strong>{emotion.capitalize()}</strong> at {data['time']:.2f}s</p>
                            <p>Score: {data['score']:.2f}</p>
                        </div>
                    </div>
                    """
            
            snapshot_gallery += "</div>"
        
        # Generate HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Video Sentiment Analysis Report</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f8f9fa;
                }}
                header {{
                    background-color: #343a40;
                    color: white;
                    padding: 20px;
                    border-radius: 5px;
                    margin-bottom: 30px;
                    text-align: center;
                }}
                h1, h2, h3 {{
                    color: #343a40;
                }}
                .summary-container {{
                    display: flex;
                    justify-content: space-between;
                    flex-wrap: wrap;
                    margin-bottom: 30px;
                }}
                .summary-card {{
                    background-color: white;
                    border-radius: 5px;
                    padding: 20px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    width: 45%;
                    margin-bottom: 20px;
                }}
                .top-emotions {{
                    display: flex;
                    justify-content: space-between;
                    margin-bottom: 30px;
                    flex-wrap: wrap;
                }}
                .emotion-card {{
                    background-color: white;
                    border-radius: 5px;
                    padding: 15px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    width: 30%;
                    text-align: center;
                    margin-bottom: 15px;
                }}
                .chart-container {{
                    display: flex;
                    justify-content: space-between;
                    flex-wrap: wrap;
                    margin-bottom: 30px;
                }}
                .chart {{
                    background-color: white;
                    border-radius: 5px;
                    padding: 20px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    width: 100%;
                    margin-bottom: 30px;
                    text-align: center;
                }}
                .chart img {{
                    max-width: 100%;
                    height: auto;
                }}
                .snapshot-gallery {{
                    display: flex;
                    flex-wrap: wrap;
                    justify-content: space-around;
                    margin-bottom: 30px;
                }}
                .snapshot-card {{
                    width: 30%;
                    background-color: white;
                    border-radius: 5px;
                    margin-bottom: 20px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    overflow: hidden;
                }}
                .snapshot-card img {{
                    width: 100%;
                    height: auto;
                }}
                .snapshot-caption {{
                    padding: 10px;
                    text-align: center;
                }}
                footer {{
                    text-align: center;
                    margin-top: 50px;
                    padding: 20px;
                    background-color: #343a40;
                    color: white;
                    border-radius: 5px;
                }}
                @media (max-width: 768px) {{
                    .summary-card, .emotion-card, .snapshot-card {{
                        width: 100%;
                    }}
                }}
            </style>
        </head>
        <body>
            <header>
                <h1>Video Sentiment Analysis Report</h1>
                <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </header>
            
            <div class="summary-container">
                <div class="summary-card">
                    <h2>Video Information</h2>
                    <p><strong>File:</strong> {video_name}</p>
                    <p><strong>Duration:</strong> {video_duration}</p>
                    <p><strong>Frames Analyzed:</strong> {analysis_results['frames_analyzed']}</p>
                </div>
                <div class="summary-card">
                    <h2>Analysis Summary</h2>
                    <p>This report presents a detailed analysis of emotions detected in the video.</p>
                    <p>The analysis was performed using DeepFace with a sampling rate of {analysis_results['sampling_rate']} frame(s).</p>
                </div>
            </div>
            
            <h2>Top Detected Emotions</h2>
            <div class="top-emotions">
                {top_emotions_html}
            </div>
            
            <div class="chart-container">
                <div class="chart">
                    <h2>Emotion Timeline</h2>
                    <p>This chart shows how emotions change throughout the video.</p>
                    <img src="{timeline_img}" alt="Emotion Timeline">
                </div>
                
                <div class="chart">
                    <h2>Emotion Distribution</h2>
                    <p>The pie chart shows the overall distribution of dominant emotions in the video.</p>
                    <img src="{distribution_img}" alt="Emotion Distribution">
                </div>
                
                <div class="chart">
                    <h2>Emotion Duration</h2>
                    <p>Time spent on each dominant emotion throughout the video.</p>
                    <img src="{duration_img}" alt="Emotion Duration">
                </div>
            </div>
            
            {snapshot_gallery}
            
            <footer>
                <p>Video Sentiment Analysis Report | &copy; {datetime.now().year}</p>
                <p>Created with VideoSentimentAnalyzer</p>
            </footer>
        </body>
        </html>
        """
        
        return html

    def run_analysis(self):
        """
        Run the complete sentiment analysis pipeline.
        
        Returns:
            dict: Analysis results and report files
        """
        # 1. Find the latest upload
        latest_upload = self.get_latest_upload()
        print(f"Latest upload folder: {latest_upload}")
        
        # 2. Find the preprocessed video
        video_path, metadata_path = self.find_preprocessed_video(latest_upload)
        print(f"Preprocessed video: {video_path}")
        print(f"Metadata file: {metadata_path}")
        
        # 3. Create report directory if it doesn't exist
        report_dir = latest_upload / 'report'
        os.makedirs(report_dir, exist_ok=True)
        
        # 4. Analyze video sentiment
        analysis_results = self.analyze_video_sentiment(video_path)
        
        # 5. Generate reports
        report_files = self.generate_report(analysis_results, report_dir)
        
        print(f"Analysis complete. Reports saved to {report_dir / 'video_report'}")
        return {
            'analysis_results': analysis_results,
            'report_files': report_files
        }

if __name__ == "__main__":
    # Get the base directory from the current file's location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Navigate to the project root by going up one level from current_dir
    base_dir = os.path.dirname(current_dir)
    
    try:
        # Create analyzer
        analyzer = VideoSentimentAnalyzer(base_dir)
        
        # Run analysis
        results = analyzer.run_analysis()
        
        print("Analysis completed successfully!")
        print(f"Reports saved to: {list(results['report_files'].values())}")
    except Exception as e:
        print(f"Error running sentiment analysis: {e}")
        print(f"Error running sentiment analysis: {e}")