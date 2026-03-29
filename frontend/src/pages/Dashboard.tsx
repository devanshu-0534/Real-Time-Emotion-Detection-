import React, { useMemo } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { AlertCircle, CheckCircle, Clock, Loader2, Image as ImageIcon, FileText, Video, Mic } from "lucide-react";
import Header from '@/components/layout/Header';
import Footer from '@/components/layout/Footer';
import { useAnalysisResults } from '@/hooks/useAnalysisResults';
import EmotionChart from '@/components/analysis/EmotionChart';
import EmotionTimeline from '@/components/analysis/EmotionTimeline';
import { AnalysisSummary, FullAnalysis, VideoReport, AudioReport } from '@/types/analysis';
import { Button } from "@/components/ui/button";
import { API_ENDPOINTS } from "@/lib/config";
import { useToast } from "@/components/ui/use-toast";

const ProcessingStep = ({ name, completed, inProgress }: { name: string; completed: boolean; inProgress: boolean }) => (
    <div className="flex items-center gap-3 p-3 bg-muted/50 rounded-lg">
        {completed ? (
            <CheckCircle className="h-5 w-5 text-sentiment-positive" />
        ) : inProgress ? (
            <Loader2 className="h-5 w-5 animate-spin text-primary" />
        ) : (
            <Clock className="h-5 w-5 text-muted-foreground" />
        )}
        <span className="text-sm font-medium capitalize">
            {name.replace(/_/g, ' ')}
        </span>
    </div>
);

const ImageDisplay = ({ src, alt }: { src: string; alt: string }) => {
    const [error, setError] = React.useState(false);
    const [loading, setLoading] = React.useState(true);

    // Debug log for image source
    React.useEffect(() => {
        console.log(`Loading image for ${alt}:`, src.slice(0, 100) + '...');
    }, [src, alt]);

    if (error) {
        return (
            <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                <div className="text-center">
                    <AlertCircle className="h-8 w-8 text-destructive mx-auto mb-2" />
                    <div className="text-sm text-muted-foreground">Failed to load image</div>
                    <div className="text-xs text-muted-foreground mt-1">{alt}</div>
                </div>
            </div>
        );
    }

    return (
        <div className="relative aspect-video bg-muted rounded-lg overflow-hidden">
            {loading && (
                <div className="absolute inset-0 flex items-center justify-center">
                    <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
                </div>
            )}
            <img
                src={src}
                alt={alt}
                className="w-full h-full object-contain"
                onError={(e) => {
                    console.error(`Error loading image for ${alt}:`, e);
                    setError(true);
                }}
                onLoad={() => {
                    console.log(`Successfully loaded image for ${alt}`);
                    setLoading(false);
                }}
                style={{ opacity: loading ? 0 : 1 }}
            />
        </div>
    );
};

const ChartErrorBoundary: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [hasError, setHasError] = React.useState(false);

    React.useEffect(() => {
        const handleError = (event: ErrorEvent) => {
            if (event.error?.toString().includes('Recharts')) {
                setHasError(true);
                event.preventDefault();
            }
        };

        window.addEventListener('error', handleError);
        return () => window.removeEventListener('error', handleError);
    }, []);

    if (hasError) {
        return (
            <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                <div className="text-center">
                    <AlertCircle className="h-8 w-8 text-destructive mx-auto mb-2" />
                    <div className="text-sm text-muted-foreground">Failed to render chart</div>
                </div>
            </div>
        );
    }

    return <>{children}</>;
};

const EmotionSummaryCard = ({ emotion, confidence, type, color }: {
    emotion: string;
    confidence: number;
    type: 'video' | 'audio';
    color: string;
}) => (
    <Card className="relative overflow-hidden">
        <div className={`absolute top-0 left-0 w-1 h-full ${color}`} />
        <CardContent className="p-4">
            <div className="flex items-center gap-3 mb-2">
                {type === 'video' ? (
                    <Video className="h-5 w-5 text-muted-foreground" />
                ) : (
                    <Mic className="h-5 w-5 text-muted-foreground" />
                )}
                <span className="text-sm font-medium text-muted-foreground">
                    {type === 'video' ? 'Video Emotion' : 'Audio Emotion'}
                </span>
            </div>
            <div className="space-y-1">
                <div className="text-2xl font-bold capitalize">{emotion}</div>
                <div className="text-sm text-muted-foreground">
                    {Math.round(confidence * 100)}% confidence
                </div>
            </div>
        </CardContent>
    </Card>
);

const AnalysisSection = ({ title, summary, full, imageUrls, onViewReport, reportType }: { 
    title: string;
    summary: AnalysisSummary | undefined;
    full: FullAnalysis | undefined;
    imageUrls: any;
    onViewReport?: () => void;
    reportType: 'video' | 'audio';
}) => (
    <div className="space-y-6">
        <div className="flex items-center justify-between">
            <h3 className="text-xl font-semibold">{title}</h3>
            {onViewReport && (
                <Button
                    variant="outline"
                    size="sm"
                    onClick={onViewReport}
                    className="gap-2"
                >
                    <FileText className="h-4 w-4" />
                    View {reportType === 'video' ? 'Sentiment Report' : 'Full Analysis'}
                </Button>
            )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {/* Emotion Distribution */}
            <Card>
                <CardContent className="p-4">
                    <h4 className="text-sm font-medium mb-3">Emotion Distribution</h4>
                    {imageUrls?.emotion_distribution ? (
                        <ImageDisplay
                            src={imageUrls.emotion_distribution}
                            alt={`${title} Emotion Distribution`}
                        />
                    ) : summary?.emotions ? (
                        <ChartErrorBoundary>
                            <EmotionChart
                                data={summary.emotions}
                                title="Distribution"
                            />
                        </ChartErrorBoundary>
                    ) : null}
                </CardContent>
            </Card>

            {/* Emotion Timeline */}
            <Card>
                <CardContent className="p-4">
                    <h4 className="text-sm font-medium mb-3">Emotion Timeline</h4>
                    {imageUrls?.emotion_timeline ? (
                        <ImageDisplay
                            src={imageUrls.emotion_timeline}
                            alt={`${title} Emotion Timeline`}
                        />
                    ) : full?.timestamps ? (
                        <ChartErrorBoundary>
                            <EmotionTimeline data={full.timestamps} />
                        </ChartErrorBoundary>
                    ) : null}
                </CardContent>
            </Card>

            {/* Emotion Duration */}
            <Card>
                <CardContent className="p-4">
                    <h4 className="text-sm font-medium mb-3">Emotion Duration</h4>
                    {imageUrls?.emotion_duration && (
                        <ImageDisplay
                            src={imageUrls.emotion_duration}
                            alt={`${title} Emotion Duration`}
                        />
                    )}
                </CardContent>
            </Card>

            {/* Additional Analysis */}
            {summary && (
                <Card className="md:col-span-2 lg:col-span-3">
                    <CardContent className="p-4">
                        <h4 className="text-sm font-medium mb-3">Detailed Analysis</h4>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {summary.duration && (
                                <div>
                                    <div className="text-sm text-muted-foreground">Duration</div>
                                    <div className="text-lg font-medium">{summary.duration.toFixed(1)}s</div>
                                </div>
                            )}
                            {summary.frames && (
                                <div>
                                    <div className="text-sm text-muted-foreground">Frames Analyzed</div>
                                    <div className="text-lg font-medium">{summary.frames}</div>
                                </div>
                            )}
                            {summary.segments && (
                                <div>
                                    <div className="text-sm text-muted-foreground">Segments</div>
                                    <div className="text-lg font-medium">{summary.segments}</div>
                                </div>
                            )}
                            {title === 'Audio Analysis' && summary.speech_text && (
                                <div className="col-span-2 md:col-span-4">
                                    <div className="text-sm text-muted-foreground mb-1">Transcribed Speech</div>
                                    <div className="text-sm bg-muted p-3 rounded-lg">{summary.speech_text}</div>
                                </div>
                            )}
                        </div>
                    </CardContent>
                </Card>
            )}
        </div>
    </div>
);

const Dashboard = () => {
    const [searchParams] = useSearchParams();
    const sessionFolder = searchParams.get('session');
    const { status, isProcessing, videoReport, audioReport, isLoading, error } = useAnalysisResults(sessionFolder);
    const { toast } = useToast();

    // The data is already parsed in the hook
    const videoSummary = videoReport?.summary as AnalysisSummary | undefined;
    const videoFull = videoReport?.full_analysis as FullAnalysis | undefined;
    const audioSummary = audioReport?.summary as AnalysisSummary | undefined;
    const audioFull = audioReport?.full_analysis as FullAnalysis | undefined;

    const handleViewReport = async (type: 'video' | 'audio') => {
        if (!sessionFolder) return;

        const url = type === 'video' 
            ? API_ENDPOINTS.VIDEO_REPORT_HTML(sessionFolder)
            : API_ENDPOINTS.AUDIO_REPORT_HTML(sessionFolder);

        try {
            // Try to open the URL directly
            const newWindow = window.open(url, '_blank');
            
            // If window.open returns null, it might be blocked by popup blocker
            if (!newWindow) {
                toast({
                    title: "Popup Blocked",
                    description: "Please allow popups to view the report.",
                    variant: "destructive",
                });
            }
        } catch (error) {
            toast({
                title: "Error",
                description: `Failed to access the ${type} report. Please try again later.`,
                variant: "destructive",
            });
            console.error(`Error accessing ${type} report:`, error);
        }
    };

    if (!sessionFolder) {
        return (
            <div className="min-h-screen flex flex-col">
                <Header />
                <main className="flex-grow py-12 px-4">
                    <div className="container mx-auto max-w-4xl">
                        <Card className="border border-border/50 shadow-sm">
                            <CardContent className="p-8">
                                <div className="text-center">
                                    <AlertCircle className="mx-auto h-12 w-12 text-muted-foreground" />
                                    <h2 className="mt-4 text-xl font-semibold">No Analysis Session</h2>
                                    <p className="mt-2 text-muted-foreground">
                                        Please upload a video or start a recording to see analysis results.
                                    </p>
                                </div>
                            </CardContent>
                        </Card>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    if (isLoading) {
        return (
            <div className="min-h-screen flex flex-col">
                <Header />
                <main className="flex-grow py-12 px-4">
                    <div className="container mx-auto max-w-4xl">
                        <Card className="border border-border/50 shadow-sm">
                            <CardContent className="p-8">
                                <div className="text-center">
                                    <Progress value={undefined} className="h-2" />
                                    <p className="mt-4 text-muted-foreground">Loading analysis results...</p>
                                </div>
                            </CardContent>
                        </Card>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    if (error) {
        return (
            <div className="min-h-screen flex flex-col">
                <Header />
                <main className="flex-grow py-12 px-4">
                    <div className="container mx-auto max-w-4xl">
                        <Card className="border border-border/50 shadow-sm">
                            <CardContent className="p-8">
                                <div className="text-center">
                                    <AlertCircle className="mx-auto h-12 w-12 text-destructive" />
                                    <h2 className="mt-4 text-xl font-semibold">Error Loading Results</h2>
                                    <p className="mt-2 text-muted-foreground">
                                        {error instanceof Error ? error.message : 'Failed to load analysis results'}
                                    </p>
                                </div>
                            </CardContent>
                        </Card>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    if (isProcessing) {
        const steps = [
            { key: 'video_preprocessing', name: 'Video Preprocessing' },
            { key: 'video_analysis', name: 'Video Analysis' },
            { key: 'audio_preprocessing', name: 'Audio Preprocessing' },
            { key: 'audio_analysis', name: 'Audio Analysis' },
        ];

        const getStepStatus = (stepKey: string) => {
            const completed = status?.details[stepKey as keyof typeof status.details] || false;
            const inProgress = !completed && steps.some((s, i) =>
                s.key === stepKey && steps.slice(0, i).every(s => status?.details[s.key as keyof typeof status.details])
            );
            return { completed, inProgress };
        };

        return (
            <div className="min-h-screen flex flex-col">
                <Header />
                <main className="flex-grow py-12 px-4">
                    <div className="container mx-auto max-w-4xl">
                        <Card className="border border-border/50 shadow-sm">
                            <CardContent className="p-8">
                                <div className="text-center mb-8">
                                    <Progress value={undefined} className="h-2" />
                                    <h2 className="mt-4 text-xl font-semibold">Processing Your Video</h2>
                                    <p className="mt-2 text-muted-foreground">
                                        We're analyzing your video and audio. This may take a few minutes.
                                    </p>
                                </div>
                                <div className="space-y-4">
                                    {steps.map((step) => {
                                        const { completed, inProgress } = getStepStatus(step.key);
                                        return (
                                            <ProcessingStep
                                                key={step.key}
                                                name={step.name}
                                                completed={completed}
                                                inProgress={inProgress}
                                            />
                                        );
                                    })}
                                </div>
                            </CardContent>
                        </Card>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    return (
        <div className="min-h-screen flex flex-col">
            <Header />
            <main className="flex-grow py-12 px-4">
                <div className="container mx-auto max-w-7xl">
                    <div className="space-y-8">
                        <div className="flex flex-col gap-6">
                            <h1 className="text-3xl font-bold">Analysis Results</h1>
                            
                            {/* Dominant Emotions Summary */}
                            {(videoSummary || audioSummary) && (
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {videoSummary?.dominant_emotion && (
                                        <EmotionSummaryCard
                                            emotion={videoSummary.dominant_emotion}
                                            confidence={videoSummary.confidence || 0}
                                            type="video"
                                            color="bg-blue-500"
                                        />
                                    )}
                                    {audioSummary?.dominant_emotion && (
                                        <EmotionSummaryCard
                                            emotion={audioSummary.dominant_emotion}
                                            confidence={audioSummary.confidence || 0}
                                            type="audio"
                                            color="bg-purple-500"
                                        />
                                    )}
                                </div>
                            )}
                        </div>
                        
                        {/* Video Analysis Section */}
                        {videoReport && (
                            <AnalysisSection
                                title="Video Analysis"
                                summary={videoSummary}
                                full={videoFull}
                                imageUrls={videoReport.imageUrls}
                                onViewReport={() => handleViewReport('video')}
                                reportType="video"
                            />
                        )}

                        {/* Audio Analysis Section */}
                        {audioReport && (
                            <AnalysisSection
                                title="Audio Analysis"
                                summary={audioSummary}
                                full={audioFull}
                                imageUrls={audioReport.imageUrls}
                                onViewReport={() => handleViewReport('audio')}
                                reportType="audio"
                            />
                        )}
                    </div>
                </div>
            </main>
            <Footer />
        </div>
    );
};

export default Dashboard;
