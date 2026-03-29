export const API_BASE_URL = 'http://localhost:5000';

export const API_ENDPOINTS = {
    UPLOAD_VIDEO: `${API_BASE_URL}/upload`,
    SAVE_RECORDING: `${API_BASE_URL}/save-recording`,
    ANALYSIS_STATUS: (sessionFolder: string) => `${API_BASE_URL}/analysis-status/${sessionFolder}`,
    START_PROCESSING: (sessionFolder: string) => `${API_BASE_URL}/start-processing/${sessionFolder}`,
    ANALYSIS_REPORT: (sessionFolder: string) => `${API_BASE_URL}/analysis-report/${sessionFolder}`,
    REPORT_IMAGE: (sessionFolder: string, reportType: string, imageName: string) => 
        `${API_BASE_URL}/report-image/${sessionFolder}/${reportType}/${imageName}`,
    VIDEO_REPORT_HTML: (sessionFolder: string) => 
        `${API_BASE_URL}/uploads/extracted/${sessionFolder}/report/video_report/sentiment_report.html`,
    AUDIO_REPORT_HTML: (sessionFolder: string) => 
        `${API_BASE_URL}/uploads/extracted/${sessionFolder}/report/audio_report/sentiment_report.html`,
} as const; 