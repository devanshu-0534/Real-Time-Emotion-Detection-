import { Card } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useEmotionAnalysis } from '@/hooks/useEmotionAnalysis';
import { Loader2 } from 'lucide-react';

interface AnalysisReportProps {
    sessionFolder: string;
}

export function AnalysisReport({ sessionFolder }: AnalysisReportProps) {
    const { status, statusError, report, reportError } = useEmotionAnalysis(sessionFolder);

    if (statusError || reportError) {
        return (
            <Card className="p-6">
                <div className="text-center text-red-500">
                    <p>Error loading analysis report.</p>
                    <p className="text-sm">{statusError?.message || reportError?.message}</p>
                </div>
            </Card>
        );
    }

    if (!status || status.status !== 'completed' || !report) {
        return (
            <Card className="p-6">
                <div className="flex items-center justify-center gap-2">
                    <Loader2 className="w-5 h-5 animate-spin" />
                    <span>Loading analysis report...</span>
                </div>
            </Card>
        );
    }

    let videoReport = null;
    let audioReport = null;
    let parseError = null;

    try {
        if (report.video_report) {
            videoReport = JSON.parse(report.video_report);
        }
        if (report.audio_report) {
            audioReport = JSON.parse(report.audio_report);
        }
    } catch (error) {
        console.error('Error parsing report:', error);
        parseError = error instanceof Error ? error.message : 'Failed to parse report data';
    }

    if (parseError) {
        return (
            <Card className="p-6">
                <div className="text-center text-red-500">
                    <p>Error parsing analysis report.</p>
                    <p className="text-sm">{parseError}</p>
                </div>
            </Card>
        );
    }

    if (!videoReport && !audioReport) {
        return (
            <Card className="p-6">
                <div className="text-center text-yellow-500">
                    <p>No analysis data available.</p>
                    <p className="text-sm">Neither video nor audio report was found.</p>
                </div>
            </Card>
        );
    }

    return (
        <Card className="p-6">
            <Tabs defaultValue="video" className="w-full">
                <TabsList className="grid w-full grid-cols-2">
                    <TabsTrigger value="video">Video Analysis</TabsTrigger>
                    <TabsTrigger value="audio">Audio Analysis</TabsTrigger>
                </TabsList>

                <TabsContent value="video" className="mt-4">
                    {videoReport ? (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-lg font-semibold mb-2">Dominant Emotion</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    <p className="text-2xl font-bold text-primary">
                                        {videoReport.dominant_emotion}
                                    </p>
                                    <p className="text-sm text-muted-foreground">
                                        Confidence: {(videoReport.confidence * 100).toFixed(1)}%
                                    </p>
                                </div>
                            </div>

                            <div>
                                <h3 className="text-lg font-semibold mb-2">Emotion Timeline</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    {/* Add EmotionTimeline component here */}
                                </div>
                            </div>

                            <div>
                                <h3 className="text-lg font-semibold mb-2">Overall Emotion Distribution</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    {/* Add EmotionChart component here */}
                                </div>
                            </div>
                        </div>
                    ) : (
                        <p className="text-center text-muted-foreground">No video analysis data available.</p>
                    )}
                </TabsContent>

                <TabsContent value="audio" className="mt-4">
                    {audioReport ? (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-lg font-semibold mb-2">Speech Sentiment</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    <p className="text-2xl font-bold text-primary">
                                        {audioReport.sentiment}
                                    </p>
                                    <p className="text-sm text-muted-foreground">
                                        Confidence: {(audioReport.confidence * 100).toFixed(1)}%
                                    </p>
                                </div>
                            </div>

                            <div>
                                <h3 className="text-lg font-semibold mb-2">Transcribed Speech</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    <p className="whitespace-pre-wrap">{audioReport.text}</p>
                                </div>
                            </div>

                            <div>
                                <h3 className="text-lg font-semibold mb-2">Emotion Distribution</h3>
                                <div className="bg-muted p-4 rounded-lg">
                                    {/* Add EmotionChart component here */}
                                </div>
                            </div>
                        </div>
                    ) : (
                        <p className="text-center text-muted-foreground">No audio analysis data available.</p>
                    )}
                </TabsContent>
            </Tabs>
        </Card>
    );
} 