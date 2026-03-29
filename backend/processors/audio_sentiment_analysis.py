import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import torch
from pathlib import Path
from transformers import Wav2Vec2FeatureExtractor, AutoModelForAudioClassification
import librosa
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

class AudioSentimentAnalyzer:
    """
    A class to analyze emotions from preprocessed audio files using wav2vec2 model.
    """
    
    # Emotion categories
    EMOTIONS = ['angry', 'calm', 'disgust', 'fearful', 'happy', 'neutral', 'sad', 'surprised']
    
    def __init__(self, base_dir):
        """
        Initialize the AudioSentimentAnalyzer.
        
        Args:
            base_dir (str): Base directory of the project
        """
        self.base_dir = Path(base_dir)
        self.uploads_dir = self.base_dir / 'uploads'
        self.extracted_dir = self.uploads_dir / 'extracted'
        
        # Load wav2vec2 model and feature extractor
        model_name = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
        self.feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(model_name)
        self.model = AutoModelForAudioClassification.from_pretrained(model_name)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        
    def get_latest_upload(self):
        """
        Find the latest upload folder based on its name (which includes a timestamp).
        
        Returns:
            Path: Path to the latest upload folder
        """
        upload_folders = [d for d in self.extracted_dir.iterdir() if d.is_dir()]
        upload_folders.sort(key=lambda x: x.name, reverse=True)
        
        if not upload_folders:
            raise ValueError("No upload folders found")
        
        return upload_folders[0]
        
    def find_preprocessed_audio(self, upload_folder):
        """
        Find the preprocessed audio in the upload folder.
        
        Args:
            upload_folder (Path): Path to the upload folder
            
        Returns:
            tuple: (Path to preprocessed audio, Path to metadata file)
        """
        report_dir = upload_folder / 'report'
        if not report_dir.exists():
            raise ValueError(f"Report directory not found in {upload_folder}. Please ensure audio preprocessing is completed first.")
        
        # First try to find preprocessing info file
        info_files = list(report_dir.glob('preprocessing_info_*.json'))
        if info_files:
            info_file = info_files[0]
            print(f"Found preprocessing info file: {info_file}")
            
            # Look for preprocessed audio file
            preprocessed_files = list(report_dir.glob('preprocessed_audio_*.wav'))
            if preprocessed_files:
                preprocessed_audio_path = preprocessed_files[0]
                print(f"Found preprocessed audio file: {preprocessed_audio_path}")
                
                # Load preprocessing steps from info file
                with open(info_file, 'r') as f:
                    preprocessing_info = json.load(f)
                    preprocessing_steps = [step['name'] for step in preprocessing_info.get('steps', [])]
                
                return preprocessed_audio_path, info_file
        
        # Fallback: look for metadata file
        metadata_files = list(report_dir.glob('*preprocessing_metadata.json'))
        if metadata_files:
            metadata_file = metadata_files[0]
            print(f"Found metadata file: {metadata_file}")
            
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            
            if 'preprocessed_audio' in metadata:
                preprocessed_audio_path = Path(metadata['preprocessed_audio'])
                preprocessing_steps = metadata.get('preprocessing_steps', ["Unknown"])
            else:
                # Look for preprocessed audio file
                preprocessed_files = list(report_dir.glob('preprocessed_audio_*.wav'))
                if not preprocessed_files:
                    raise ValueError(f"No preprocessed audio found in {report_dir}. Please ensure audio preprocessing is completed first.")
                preprocessed_audio_path = preprocessed_files[0]
                preprocessing_steps = ["Unknown - using found file"]
        else:
            # Last resort: look for preprocessed audio file directly
            preprocessed_files = list(report_dir.glob('preprocessed_audio_*.wav'))
            if not preprocessed_files:
                raise ValueError(f"No preprocessed audio found in {report_dir}. Please ensure audio preprocessing is completed first.")
            preprocessed_audio_path = preprocessed_files[0]
            metadata_file = None
            preprocessing_steps = ["Unknown - no metadata found"]
        
        if not preprocessed_audio_path.exists():
            raise ValueError(f"Preprocessed audio not found at {preprocessed_audio_path}. Please ensure audio preprocessing is completed first.")
            
        print(f"Using preprocessed audio: {preprocessed_audio_path}")
        print(f"Preprocessing steps applied: {', '.join(preprocessing_steps)}")
        
        return preprocessed_audio_path, metadata_file
    
    def analyze_audio_sentiment(self, audio_path, segment_duration=3.0):
        """
        Analyze sentiment from an audio file using wav2vec2 model.
        
        Args:
            audio_path (Path): Path to the audio file
            segment_duration (float): Duration of each audio segment in seconds
            
        Returns:
            dict: Sentiment analysis results
        """
        print(f"Analyzing audio sentiment: {audio_path}")
        
        # Load audio file
        audio, sr = librosa.load(str(audio_path), sr=16000)
        duration = len(audio) / sr
        
        # Split audio into segments
        segment_samples = int(segment_duration * sr)
        segments = [audio[i:i + segment_samples] for i in range(0, len(audio), segment_samples)]
        timestamps = [i * segment_duration for i in range(len(segments))]
        
        results = []
        emotion_peaks = {emotion: {'score': 0, 'time': 0} for emotion in self.EMOTIONS}
        
        for segment, timestamp in zip(segments, timestamps):
            if len(segment) < sr:  # Skip segments shorter than 1 second
                continue
                
            # Extract features
            inputs = self.feature_extractor(
                segment, 
                sampling_rate=sr, 
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            # Get model predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=1)
                
            # Convert predictions to emotion scores
            scores = predictions[0].cpu().numpy()
            dominant_emotion = self.EMOTIONS[scores.argmax()]
            
            # Store results
            result = {
                'timestamp': timestamp,
                'emotions': {emotion: float(score) for emotion, score in zip(self.EMOTIONS, scores)},
                'dominant_emotion': dominant_emotion
            }
            results.append(result)
            
            # Update emotion peaks
            for emotion, score in zip(self.EMOTIONS, scores):
                if score > emotion_peaks[emotion]['score']:
                    emotion_peaks[emotion]['score'] = float(score)
                    emotion_peaks[emotion]['time'] = timestamp
        
        # Compile final analysis results
        analysis_results = {
            'audio_path': str(audio_path),
            'duration': duration,
            'segments_analyzed': len(results),
            'segment_duration': segment_duration,
            'emotion_data': results,
            'emotion_peaks': emotion_peaks
        }
        
        return analysis_results
    
    def generate_report(self, analysis_results, output_dir):
        """
        Generate visualization reports from the analysis results.
        
        Args:
            analysis_results (dict): Results from analyze_audio_sentiment
            output_dir (Path): Directory to save the reports
            
        Returns:
            dict: Paths to the generated report files
        """
        # Create audio_report directory
        audio_report_dir = output_dir / 'audio_report'
        os.makedirs(audio_report_dir, exist_ok=True)
        
        # Create DataFrame for analysis
        emotion_data = analysis_results['emotion_data']
        df = pd.DataFrame(emotion_data)
        
        # Dictionary to store report paths
        report_files = {}
        
        # 1. Generate overall sentiment summary
        summary = {
            'audio_duration': analysis_results['duration'],
            'dominant_emotions': {},
            'emotion_stats': {}
        }
        
        # Count occurrences of each dominant emotion
        dominant_counts = df['dominant_emotion'].value_counts().to_dict()
        total_segments = len(df)
        
        for emotion, count in dominant_counts.items():
            percentage = (count / total_segments) * 100
            summary['dominant_emotions'][emotion] = {
                'segments': int(count),
                'percentage': percentage,
                'duration': (count / total_segments) * analysis_results['duration']
            }
        
        # Calculate stats for each emotion
        for emotion in self.EMOTIONS:
            values = [result['emotions'][emotion] for result in emotion_data]
            summary['emotion_stats'][emotion] = {
                'min': min(values),
                'max': max(values),
                'avg': sum(values) / len(values),
                'peak_time': analysis_results['emotion_peaks'][emotion]['time']
            }
        
        # Save summary to JSON
        summary_path = audio_report_dir / 'sentiment_summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=4)
        report_files['summary'] = str(summary_path)
        
        # 2. Generate emotion timeline chart
        plt.figure(figsize=(12, 6))
        
        timestamps = [result['timestamp'] for result in emotion_data]
        for emotion in self.EMOTIONS:
            values = [result['emotions'][emotion] for result in emotion_data]
            plt.plot(timestamps, values, label=emotion)
        
        plt.xlabel('Time (seconds)')
        plt.ylabel('Emotion Score')
        plt.title('Emotion Analysis Over Time')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        timeline_path = audio_report_dir / 'emotion_timeline.png'
        plt.savefig(timeline_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['timeline'] = str(timeline_path)
        
        # 3. Generate emotion distribution pie chart
        plt.figure(figsize=(10, 10))
        
        labels = list(dominant_counts.keys())
        sizes = list(dominant_counts.values())
        
        sorted_data = sorted(zip(labels, sizes), key=lambda x: x[1], reverse=True)
        labels, sizes = zip(*sorted_data)
        
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, shadow=True)
        plt.axis('equal')
        plt.title('Distribution of Dominant Emotions')
        
        pie_path = audio_report_dir / 'emotion_distribution.png'
        plt.savefig(pie_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['distribution'] = str(pie_path)
        
        # 4. Generate emotion duration bar chart
        plt.figure(figsize=(10, 6))
        
        emotions = list(summary['dominant_emotions'].keys())
        durations = [info['duration'] for info in summary['dominant_emotions'].values()]
        
        sorted_data = sorted(zip(emotions, durations), key=lambda x: x[1], reverse=True)
        emotions, durations = zip(*sorted_data)
        
        bars = plt.bar(emotions, durations)
        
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
        
        duration_path = audio_report_dir / 'emotion_duration.png'
        plt.savefig(duration_path, dpi=300, bbox_inches='tight')
        plt.close()
        report_files['duration'] = str(duration_path)
        
        # 5. Generate HTML report
        html_report = self._generate_html_report(analysis_results, summary, report_files)
        html_path = audio_report_dir / 'sentiment_report.html'
        
        with open(html_path, 'w') as f:
            f.write(html_report)
        
        report_files['html'] = str(html_path)
        
        # 6. Save full analysis results
        full_results_path = audio_report_dir / 'full_analysis_results.json'
        
        with open(full_results_path, 'w') as f:
            json.dump(analysis_results, f, indent=2)
        
        report_files['full_results'] = str(full_results_path)
        
        return report_files
    
    def _generate_html_report(self, analysis_results, summary, report_files):
        """
        Generate a comprehensive HTML report.
        
        Args:
            analysis_results (dict): Analysis results
            summary (dict): Summary data
            report_files (dict): Paths to report files
            
        Returns:
            str: HTML content
        """
        from datetime import datetime
        
        # Get relative paths for images
        timeline_img = 'emotion_timeline.png'
        distribution_img = 'emotion_distribution.png'
        duration_img = 'emotion_duration.png'
        
        # Extract data for display
        audio_name = os.path.basename(analysis_results['audio_path'])
        audio_duration = f"{summary['audio_duration']:.2f} seconds"
        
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
                <p>{data['percentage']:.1f}% of audio</p>
                <p>{data['duration']:.2f} seconds</p>
            </div>
            """
        
        # Generate HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Audio Sentiment Analysis Report</title>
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
                footer {{
                    text-align: center;
                    margin-top: 50px;
                    padding: 20px;
                    background-color: #343a40;
                    color: white;
                    border-radius: 5px;
                }}
                @media (max-width: 768px) {{
                    .summary-card, .emotion-card {{
                        width: 100%;
                    }}
                }}
            </style>
        </head>
        <body>
            <header>
                <h1>Audio Sentiment Analysis Report</h1>
                <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </header>
            
            <div class="summary-container">
                <div class="summary-card">
                    <h2>Audio Information</h2>
                    <p><strong>File:</strong> {audio_name}</p>
                    <p><strong>Duration:</strong> {audio_duration}</p>
                    <p><strong>Segments Analyzed:</strong> {analysis_results['segments_analyzed']}</p>
                </div>
                <div class="summary-card">
                    <h2>Analysis Summary</h2>
                    <p>This report presents a detailed analysis of emotions detected in the audio.</p>
                    <p>The analysis was performed using wav2vec2 model with {analysis_results['segment_duration']}s segments.</p>
                </div>
            </div>
            
            <h2>Top Detected Emotions</h2>
            <div class="top-emotions">
                {top_emotions_html}
            </div>
            
            <div class="chart-container">
                <div class="chart">
                    <h2>Emotion Timeline</h2>
                    <p>This chart shows how emotions change throughout the audio.</p>
                    <img src="{timeline_img}" alt="Emotion Timeline">
                </div>
                
                <div class="chart">
                    <h2>Emotion Distribution</h2>
                    <p>The pie chart shows the overall distribution of dominant emotions in the audio.</p>
                    <img src="{distribution_img}" alt="Emotion Distribution">
                </div>
                
                <div class="chart">
                    <h2>Emotion Duration</h2>
                    <p>Time spent on each dominant emotion throughout the audio.</p>
                    <img src="{duration_img}" alt="Emotion Duration">
                </div>
            </div>
            
            <footer>
                <p>Audio Sentiment Analysis Report | &copy; {datetime.now().year}</p>
                <p>Created with AudioSentimentAnalyzer</p>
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
        
        # 2. Find the preprocessed audio
        audio_path, metadata_path = self.find_preprocessed_audio(latest_upload)
        print(f"Preprocessed audio: {audio_path}")
        print(f"Metadata file: {metadata_path}")
        
        # 3. Create report directory if it doesn't exist
        report_dir = latest_upload / 'report'
        os.makedirs(report_dir, exist_ok=True)
        
        # 4. Analyze audio sentiment
        analysis_results = self.analyze_audio_sentiment(audio_path)
        
        # 5. Generate reports
        report_files = self.generate_report(analysis_results, report_dir)
        
        print(f"Analysis complete. Reports saved to {report_dir / 'audio_report'}")
        return {
            'analysis_results': analysis_results,
            'report_files': report_files
        }

if __name__ == "__main__":
    # Get the base directory from the current file's location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(current_dir)
    
    try:
        # Create analyzer
        analyzer = AudioSentimentAnalyzer(base_dir)
        
        # Run analysis
        results = analyzer.run_analysis()
        
        print("Analysis completed successfully!")
        print(f"Reports saved to: {list(results['report_files'].values())}")
    except Exception as e:
        print(f"Error running sentiment analysis: {e}")