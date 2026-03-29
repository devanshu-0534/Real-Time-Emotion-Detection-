import { useMutation, useQuery } from "@tanstack/react-query";
import { API_ENDPOINTS } from "@/lib/config";

interface AnalysisResponse {
    message: string;
    filename: string;
    session_folder?: string;
    pipeline_results?: {
        session_folder: string;
        steps: Array<{
            name: string;
            status: string;
            error: string | null;
        }>;
    };
}

interface AnalysisStatus {
    status: 'pending' | 'processing' | 'completed' | 'error';
    details: {
        video_preprocessing: boolean;
        video_analysis: boolean;
        audio_preprocessing: boolean;
        audio_analysis: boolean;
    };
    error?: string;
}

interface AnalysisReport {
    video_report: string | null;
    audio_report: string | null;
}

export const useEmotionAnalysis = (sessionFolder?: string) => {
    const uploadVideo = useMutation({
        mutationFn: async (file: File) => {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch(API_ENDPOINTS.UPLOAD_VIDEO, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to upload video');
            }

            return response.json() as Promise<AnalysisResponse>;
        },
    });

    const startProcessing = useMutation({
        mutationFn: async (sessionFolder: string) => {
            const response = await fetch(API_ENDPOINTS.START_PROCESSING(sessionFolder), {
                method: 'POST',
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to start processing');
            }

            return response.json() as Promise<AnalysisResponse>;
        },
    });

    const saveRecording = useMutation({
        mutationFn: async (blob: Blob) => {
            const formData = new FormData();
            formData.append('media', blob, 'recording.webm');

            const response = await fetch(API_ENDPOINTS.SAVE_RECORDING, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to save recording');
            }

            return response.json() as Promise<AnalysisResponse>;
        },
    });

    const { data: status, error: statusError, refetch: refetchStatus } = useQuery<AnalysisStatus>({
        queryKey: ['analysisStatus', sessionFolder],
        queryFn: async () => {
            if (!sessionFolder) throw new Error('No session folder provided');
            
            const response = await fetch(API_ENDPOINTS.ANALYSIS_STATUS(sessionFolder));
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to check analysis status');
            }
            return response.json();
        },
        enabled: !!sessionFolder,
        refetchInterval: (data) => 
            data?.status === 'completed' || data?.status === 'error' ? false : 500,
    });

    const { data: report, error: reportError } = useQuery<AnalysisReport>({
        queryKey: ['analysisReport', sessionFolder],
        queryFn: async () => {
            if (!sessionFolder) throw new Error('No session folder provided');
            
            const response = await fetch(API_ENDPOINTS.ANALYSIS_REPORT(sessionFolder));
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to fetch report');
            }
            return response.json();
        },
        enabled: !!sessionFolder && status?.status === 'completed',
    });

    return {
        uploadVideo,
        startProcessing,
        saveRecording,
        status,
        statusError,
        report,
        reportError,
        refetchStatus,
    };
}; 