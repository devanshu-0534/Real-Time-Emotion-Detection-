import os
import re
import json
import logging
import librosa
import numpy as np
import soundfile as sf
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AudioPreprocessor:
    def __init__(self, base_dir):
        """Initialize audio preprocessor with base directory path.
        
        Args:
            base_dir (str or Path): Base directory containing 'extracted' folder
        """
        self.base_dir = Path(base_dir)
        self.uploads_dir = self.base_dir / "uploads"
        self.extracted_dir = self.uploads_dir / "extracted"
        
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
        
    def find_audio_file(self, session_folder):
        """Find audio file in the given session folder.
        
        Args:
            session_folder (Path): Path to session folder
            
        Returns:
            Path: Path to audio file or None if not found
        """
        if not session_folder.exists():
            logger.error(f"Session folder not found: {session_folder}")
            return None
            
        for item in session_folder.iterdir():
            if item.is_file() and item.name.startswith("audio_"):
                logger.info(f"Audio file found: {item}")
                return item
                
        logger.error(f"No audio file found in session folder: {session_folder}")
        return None
        
    def ensure_report_directory(self, session_folder):
        """Ensure report directory exists in the session folder.
        
        Args:
            session_folder (Path): Path to session folder
            
        Returns:
            Path: Path to report directory
        """
        report_dir = session_folder / "report"
        report_dir.mkdir(exist_ok=True)
        logger.info(f"Report directory ensured: {report_dir}")
        return report_dir
        
    def preprocess_audio(self, audio_path, target_sr=16000):
        """Preprocess audio for better sentiment analysis.
        
        Args:
            audio_path (Path): Path to audio file
            target_sr (int): Target sample rate
            
        Returns:
            tuple: (preprocessed_audio, sample_rate, preprocessing_info)
        """
        logger.info(f"Loading audio file: {audio_path}")
        
        # Load audio with librosa
        y, sr = librosa.load(audio_path, sr=None)
        
        preprocessing_info = {
            "original": {
                "sample_rate": sr,
                "duration": librosa.get_duration(y=y, sr=sr),
                "shape": y.shape
            },
            "steps": []
        }
        
        # Step 1: Resample if necessary
        if sr != target_sr:
            logger.info(f"Resampling from {sr}Hz to {target_sr}Hz")
            y = librosa.resample(y, orig_sr=sr, target_sr=target_sr)
            sr = target_sr
            preprocessing_info["steps"].append({
                "name": "resample",
                "params": {"target_sr": target_sr}
            })
        
        # Step 2: Noise reduction using spectral gating
        y_denoised = self._reduce_noise(y, sr)
        preprocessing_info["steps"].append({
            "name": "noise_reduction",
            "params": {"method": "spectral_gating"}
        })
        
        # Step 3: Normalization (peak normalization)
        y_normalized = librosa.util.normalize(y_denoised)
        preprocessing_info["steps"].append({
            "name": "normalize",
            "params": {"method": "peak"}
        })
        
        # Step 4: Trim silence from beginning and end
        y_trimmed, trim_indices = librosa.effects.trim(y_normalized, top_db=30)
        preprocessing_info["steps"].append({
            "name": "trim_silence",
            "params": {"top_db": 30}
        })
        
        preprocessing_info["processed"] = {
            "sample_rate": sr,
            "duration": librosa.get_duration(y=y_trimmed, sr=sr),
            "shape": y_trimmed.shape
        }
        
        return y_trimmed, sr, preprocessing_info
    
    def _reduce_noise(self, y, sr):
        """Reduce noise using spectral gating.
        
        This is a simplified implementation. For production, consider using
        specialized libraries like noisereduce.
        
        Args:
            y (np.ndarray): Audio signal
            sr (int): Sample rate
            
        Returns:
            np.ndarray: Denoised audio signal
        """
        # Calculate spectrogram
        D = librosa.stft(y)
        
        # Estimate noise from a portion of the signal (first 0.5 seconds)
        noise_length = min(int(0.5 * sr), len(y) // 4)
        noise_stft = librosa.stft(y[:noise_length])
        noise_mag = np.mean(np.abs(noise_stft), axis=1)
        
        # Apply spectral gating
        mag = np.abs(D)
        phase = np.angle(D)
        
        # Create a mask based on noise level
        mask = (mag - 2 * noise_mag.reshape(-1, 1)) > 0
        
        # Apply mask
        mag_denoised = mag * mask
        D_denoised = mag_denoised * np.exp(1j * phase)
        
        # Inverse STFT
        y_denoised = librosa.istft(D_denoised, length=len(y))
        
        return y_denoised
    
    def extract_audio_features(self, y, sr):
        """Extract audio features useful for sentiment analysis.
        
        Args:
            y (np.ndarray): Audio signal
            sr (int): Sample rate
            
        Returns:
            dict: Dictionary of extracted features
        """
        features = {}
        
        # MFCCs (Mel-frequency cepstral coefficients) - capture timbre
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        features["mfccs_mean"] = np.mean(mfccs, axis=1).tolist()
        features["mfccs_std"] = np.std(mfccs, axis=1).tolist()
        
        # Spectral features
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        features["spectral_centroid_mean"] = float(np.mean(spectral_centroid))
        
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        features["spectral_rolloff_mean"] = float(np.mean(spectral_rolloff))
        
        # Energy features
        features["rms_energy_mean"] = float(np.mean(librosa.feature.rms(y=y)[0]))
        
        # Pitch features
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitches_max = np.argmax(magnitudes, axis=0)
        pitches_max = [pitches[i, t] for t, i in enumerate(pitches_max)]
        features["pitch_mean"] = float(np.mean([p for p in pitches_max if p > 0]))
        
        # Zero crossing rate - related to perceived noisiness
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        features["zero_crossing_rate_mean"] = float(np.mean(zcr))
        
        return features
        
    def process_latest_session(self):
        """Process audio from latest session, preprocess it, and save results."""
        # Find the latest session folder
        session_folder = self.find_latest_session_folder()
        if not session_folder:
            return False
            
        # Find audio file in the session folder
        audio_file = self.find_audio_file(session_folder)
        if not audio_file:
            return False
            
        # Ensure report directory exists
        report_dir = self.ensure_report_directory(session_folder)
            
        # Preprocess audio
        processed_audio, sr, preprocessing_info = self.preprocess_audio(audio_file)
        
        # Extract features for sentiment analysis
        audio_features = self.extract_audio_features(processed_audio, sr)
        
        # Create output filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_out_path = report_dir / f"preprocessed_audio_{timestamp}.wav"
        json_out_path = report_dir / f"preprocessing_info_{timestamp}.json"
        features_out_path = report_dir / f"audio_features_{timestamp}.json"
        
        # Save preprocessed audio
        logger.info(f"Saving preprocessed audio to: {audio_out_path}")
        sf.write(audio_out_path, processed_audio, sr)
        
        # Save preprocessing info
        preprocessing_info["source_file"] = str(audio_file)
        preprocessing_info["output_file"] = str(audio_out_path)
        preprocessing_info["timestamp"] = timestamp
        
        logger.info(f"Saving preprocessing info to: {json_out_path}")
        with open(json_out_path, 'w') as f:
            json.dump(preprocessing_info, f, indent=2)
        
        # Save audio features
        logger.info(f"Saving audio features to: {features_out_path}")
        with open(features_out_path, 'w') as f:
            json.dump(audio_features, f, indent=2)
            
        logger.info("Audio preprocessing completed successfully")
        
        return {
            "session_folder": str(session_folder),
            "original_audio": str(audio_file),
            "preprocessed_audio": str(audio_out_path),
            "preprocessing_info": str(json_out_path),
            "audio_features": str(features_out_path)
        }


if __name__ == "__main__":
    # Get the base directory from the current file's location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Navigate to the project root by going up one level from current_dir
    base_dir = os.path.dirname(current_dir)
    
    processor = AudioPreprocessor(base_dir)
    result = processor.process_latest_session()
    
    if result:
        print("Processing completed successfully:")
        for key, value in result.items():
            print(f"  {key}: {value}")
    else:
        print("Processing failed.")