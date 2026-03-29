// File: project/static/script.js
// Video Recording
const startRecordingBtn = document.getElementById('startRecording');
const stopRecordingBtn = document.getElementById('stopRecording');
const videoPlayback = document.getElementById('videoPlayback');
const uploadVideoBtn = document.getElementById('uploadVideo');

// File Upload
const videoFileUpload = document.getElementById('videoFileUpload');
const uploadVideoFileBtn = document.getElementById('uploadVideoFile');

// Progress Elements
const progressSection = document.getElementById('progressSection');
const resultsSection = document.getElementById('resultsSection');
const currentOperation = document.getElementById('currentOperation');

let videoRecorder;
let videoStream;
let statusCheckInterval;
let isProcessing = false;

// Progress tracking
const steps = ['videoPreprocessing', 'videoAnalysis', 'audioPreprocessing', 'audioAnalysis'];
let currentSessionFolder = null;
let lastStatus = {};

function setLoading(button, isLoading) {
    if (isLoading) {
        button.disabled = true;
        button.innerHTML = '<span class="spinner"></span> Processing...';
    } else {
        button.disabled = false;
        button.innerHTML = button.getAttribute('data-original-text') || button.innerHTML;
    }
}

function updateStepStatus(step, status, force = false) {
    const icon = document.getElementById(`${step}Icon`);
    const statusElement = document.getElementById(`${step}Status`);
    
    // Only update if status has changed or force update
    if (!force && lastStatus[step] === status) return;
    
    // Remove all existing status classes
    icon.classList.remove('pending', 'processing', 'completed', 'error');
    
    // Add new status class
    icon.classList.add(status);
    
    // Update status text
    statusElement.textContent = status.charAt(0).toUpperCase() + status.slice(1);
    
    // Store the new status
    lastStatus[step] = status;
    
    // Update current operation text
    if (status === 'processing') {
        currentOperation.textContent = `Currently processing: ${step.replace(/([A-Z])/g, ' $1').toLowerCase()}...`;
    }
}

function validateProcessingOrder(data) {
    // Ensure processing order is correct
    if (data.details.audio_analysis && !data.details.audio_preprocessing) {
        data.details.audio_analysis = false;
    }
    if (data.details.video_analysis && !data.details.video_preprocessing) {
        data.details.video_analysis = false;
    }
    return data;
}

function checkProgress() {
    if (!currentSessionFolder || !isProcessing) return;
    
    fetch(`/analysis-status/${currentSessionFolder}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error checking status:', data.error);
                return;
            }
            
            // Validate processing order
            data = validateProcessingOrder(data);
            
            // Update step statuses based on details
            const details = data.details;
            
            // Video Preprocessing
            if (details.video_preprocessing) {
                updateStepStatus('videoPreprocessing', 'completed');
            } else {
                updateStepStatus('videoPreprocessing', 'processing');
            }
            
            // Video Analysis
            if (details.video_analysis) {
                updateStepStatus('videoAnalysis', 'completed');
            } else if (details.video_preprocessing) {
                updateStepStatus('videoAnalysis', 'processing');
            }
            
            // Audio Preprocessing
            if (details.audio_preprocessing) {
                updateStepStatus('audioPreprocessing', 'completed');
            } else if (details.video_analysis) {
                updateStepStatus('audioPreprocessing', 'processing');
            }
            
            // Audio Analysis
            if (details.audio_analysis) {
                updateStepStatus('audioAnalysis', 'completed');
            } else if (details.audio_preprocessing) {
                updateStepStatus('audioAnalysis', 'processing');
            }
            
            // If all steps are completed
            if (data.status === 'completed') {
                clearInterval(statusCheckInterval);
                currentOperation.textContent = 'Processing completed successfully!';
                resultsSection.style.display = 'block';
                isProcessing = false;
            }
            // If there was an error
            else if (data.status === 'error') {
                clearInterval(statusCheckInterval);
                currentOperation.textContent = 'Error during processing. Please try again.';
                isProcessing = false;
            }
        })
        .catch(error => {
            console.error('Error checking progress:', error);
            currentOperation.textContent = 'Error checking progress. Please refresh the page.';
        });
}

function startProgressTracking(sessionFolder) {
    if (isProcessing) {
        console.log('Already processing a video...');
        return;
    }
    
    // Reset and show progress section
    progressSection.style.display = 'block';
    resultsSection.style.display = 'none';
    currentSessionFolder = sessionFolder;
    isProcessing = true;
    lastStatus = {};
    
    // Reset all steps to pending
    steps.forEach(step => updateStepStatus(step, 'pending', true));
    
    // Start progress checking more frequently (every 500ms)
    statusCheckInterval = setInterval(checkProgress, 500);
}

// Video Recording Functions
async function startRecording() {
    try {
        // Request video and audio permissions
        videoStream = await navigator.mediaDevices.getUserMedia({ 
            video: true, 
            audio: true 
        });
        
        // Set video source and play preview
        videoPlayback.srcObject = videoStream;
        videoPlayback.style.display = 'block';
        videoPlayback.play();

        // Create MediaRecorder
        videoRecorder = new MediaRecorder(videoStream);
        const videoChunks = [];

        videoRecorder.ondataavailable = (event) => {
            videoChunks.push(event.data);
        };

        videoRecorder.onstop = () => {
            // Create video blob
            const videoBlob = new Blob(videoChunks, { type: 'video/webm' });
            
            // Create playable video URL
            videoPlayback.src = URL.createObjectURL(videoBlob);
            
            // Show upload button
            uploadVideoBtn.style.display = 'block';
            uploadVideoBtn.setAttribute('data-original-text', uploadVideoBtn.innerHTML);

            // Store blob for later upload
            window.videoBlob = videoBlob;
        };

        // Start recording
        videoRecorder.start();
        startRecordingBtn.disabled = true;
        stopRecordingBtn.disabled = false;
    } catch (err) {
        console.error('Error starting video recording:', err);
        alert('Error starting video recording: ' + err.message);
    }
}

function stopRecording() {
    // Stop video recorder
    videoRecorder.stop();
    
    // Stop all tracks
    videoStream.getTracks().forEach(track => track.stop());
    
    // Reset button states
    startRecordingBtn.disabled = false;
    stopRecordingBtn.disabled = true;
}

// Upload Recorded Video
async function uploadRecordedVideo() {
    if (!window.videoBlob) {
        alert('No video recorded');
        return;
    }
    
    if (isProcessing) {
        alert('Already processing a video. Please wait...');
        return;
    }

    setLoading(uploadVideoBtn, true);

    const formData = new FormData();
    formData.append('media', window.videoBlob, 'recording.webm');
    formData.append('type', 'video');

    try {
        const response = await fetch('/save-recording', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        
        if (response.ok) {
            uploadVideoBtn.style.display = 'none';
            startProgressTracking(result.pipeline_results.session_folder);
        } else {
            alert('Upload failed: ' + result.error);
            setLoading(uploadVideoBtn, false);
        }
    } catch (err) {
        console.error('Upload error:', err);
        alert('Upload error: ' + err.message);
        setLoading(uploadVideoBtn, false);
    }
}

// Direct File Upload Function
async function uploadVideoFile() {
    const file = videoFileUpload.files[0];
    if (!file) {
        alert('Please select a video file');
        return;
    }
    
    if (isProcessing) {
        alert('Already processing a video. Please wait...');
        return;
    }

    setLoading(uploadVideoFileBtn, true);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', 'video');

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        
        if (response.ok) {
            videoFileUpload.value = ''; // Clear the file input
            startProgressTracking(result.pipeline_results.session_folder);
        } else {
            alert('Upload failed: ' + result.error);
            setLoading(uploadVideoFileBtn, false);
        }
    } catch (err) {
        console.error('Upload error:', err);
        alert('Upload error: ' + err.message);
        setLoading(uploadVideoFileBtn, false);
    }
}

// Store original button text
document.addEventListener('DOMContentLoaded', () => {
    uploadVideoFileBtn.setAttribute('data-original-text', uploadVideoFileBtn.innerHTML);
});

// Event Listeners
startRecordingBtn.addEventListener('click', startRecording);
stopRecordingBtn.addEventListener('click', stopRecording);
uploadVideoBtn.addEventListener('click', uploadRecordedVideo);
uploadVideoFileBtn.addEventListener('click', uploadVideoFile);