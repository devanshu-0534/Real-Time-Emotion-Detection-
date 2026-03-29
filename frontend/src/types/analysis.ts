export interface EmotionData {
    emotion: string;
    score: number;
}

export interface TimelineData {
    timestamp: number;
    emotion: string;
    confidence: number;
}

export interface AnalysisSummary {
    dominant_emotion?: string;
    confidence?: number;
    emotions?: Record<string, number>;
    speech_text?: string;
    duration?: number;
    frames?: number;
    segments?: number;
    percentages?: Record<string, number>;
}

export interface AnalysisImages {
    emotion_distribution?: string;
    emotion_timeline?: string;
    emotion_duration?: string;
}

export interface AnalysisImageUrls {
    emotion_distribution?: string;
    emotion_timeline?: string;
    emotion_duration?: string;
}

export interface FullAnalysis {
    video_path?: string;
    audio_path?: string;
    timestamps?: TimelineData[];
    frames_data?: EmotionData[];
}

export interface VideoReport {
    summary: string | AnalysisSummary;
    full_analysis: string | FullAnalysis;
    images: AnalysisImages;
    imageUrls?: AnalysisImageUrls;
}

export interface AudioReport {
    summary: string | AnalysisSummary;
    full_analysis: string | FullAnalysis;
    images: AnalysisImages;
    imageUrls?: AnalysisImageUrls;
}

export interface AnalysisReport {
    video: VideoReport;
    audio: AudioReport;
} 