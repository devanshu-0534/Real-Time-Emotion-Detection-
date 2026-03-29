import { useQuery, Query } from "@tanstack/react-query";
import { API_ENDPOINTS } from "@/lib/config";
import { VideoReport, AudioReport, AnalysisReport } from "@/types/analysis";

interface AnalysisStatus {
    status: 'completed' | 'processing' | 'pending';
    details: {
        video_preprocessing: boolean;
        video_analysis: boolean;
        audio_preprocessing: boolean;
        audio_analysis: boolean;
    };
    error?: string;
}

function safeParse<T>(json: string | T): T | undefined {
    if (typeof json === 'string') {
        try {
            console.log('Parsing JSON string:', json.slice(0, 100) + '...');
            const parsed = JSON.parse(json) as T;
            console.log('Successfully parsed to:', parsed);
            return parsed;
        } catch (error) {
            console.error('Failed to parse JSON:', error);
            return undefined;
        }
    }
    console.log('Already parsed data:', json);
    return json;
}

function getImageUrls(sessionFolder: string, images: { [key: string]: string | undefined }, reportType: 'video' | 'audio') {
    const result: { [key: string]: string } = {};
    for (const [key, value] of Object.entries(images)) {
        if (value) {
            // Check if the value is a base64 string
            if (value.startsWith('iVBOR')) {
                // It's a base64 PNG image
                result[key] = `data:image/png;base64,${value}`;
            } else {
                // It's a file path
                result[key] = API_ENDPOINTS.REPORT_IMAGE(sessionFolder, reportType, value);
            }
        }
    }
    return result;
}

export const useAnalysisResults = (sessionFolder: string | null) => {
    const fetchStatus = useQuery<AnalysisStatus, Error>({
        queryKey: ['analysis-status', sessionFolder],
        queryFn: async (): Promise<AnalysisStatus> => {
            if (!sessionFolder) throw new Error('No session folder provided');
            console.log('Fetching status for session:', sessionFolder);
            const response = await fetch(API_ENDPOINTS.ANALYSIS_STATUS(sessionFolder));
            if (!response.ok) {
                throw new Error('Failed to fetch analysis status');
            }
            const data = await response.json();
            console.log('Status response:', data);
            return data;
        },
        enabled: !!sessionFolder,
        refetchInterval: (query: Query<AnalysisStatus, Error>) => {
            const data = query.state.data;
            return data && data.status === 'processing' ? 2000 : false;
        },
    });

    const fetchReport = useQuery<AnalysisReport, Error>({
        queryKey: ['analysis-report', sessionFolder],
        queryFn: async (): Promise<AnalysisReport> => {
            if (!sessionFolder) throw new Error('No session folder provided');
            console.log('Fetching report for session:', sessionFolder);
            const response = await fetch(API_ENDPOINTS.ANALYSIS_REPORT(sessionFolder));
            if (!response.ok) {
                throw new Error('Failed to fetch analysis report');
            }
            const data = await response.json();
            console.log('Raw report data:', data);
            
            // Parse JSON strings in the response
            if (data.video) {
                console.log('Parsing video data...');
                data.video.summary = safeParse(data.video.summary);
                data.video.full_analysis = safeParse(data.video.full_analysis);
                // Generate image URLs for video
                if (data.video.images) {
                    data.video.imageUrls = getImageUrls(sessionFolder, data.video.images, 'video');
                    console.log('Video image URLs:', data.video.imageUrls);
                }
            }
            if (data.audio) {
                console.log('Parsing audio data...');
                data.audio.summary = safeParse(data.audio.summary);
                data.audio.full_analysis = safeParse(data.audio.full_analysis);
                // Generate image URLs for audio
                if (data.audio.images) {
                    data.audio.imageUrls = getImageUrls(sessionFolder, data.audio.images, 'audio');
                    console.log('Audio image URLs:', data.audio.imageUrls);
                }
            }
            
            console.log('Final parsed report:', data);
            return data;
        },
        enabled: !!sessionFolder && (fetchStatus.data?.status === 'completed'),
    });

    const result = {
        status: fetchStatus.data,
        isProcessing: fetchStatus.data?.status === 'processing',
        videoReport: fetchReport.data?.video,
        audioReport: fetchReport.data?.audio,
        isLoading: fetchStatus.isLoading || fetchReport.isLoading,
        error: fetchStatus.error || fetchReport.error,
    };

    console.log('Hook result:', result);
    return result;
}; 