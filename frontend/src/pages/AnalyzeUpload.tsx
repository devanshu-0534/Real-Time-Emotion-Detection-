import { useState, useCallback, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { useEmotionAnalysis } from '@/hooks/useEmotionAnalysis';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { useToast } from '@/components/ui/use-toast';
import { Upload, Video, Loader2, CheckCircle2, AlertCircle, BarChart } from 'lucide-react';

interface ProcessingStep {
    name: string;
    status: 'pending' | 'processing' | 'completed' | 'error';
    error?: string;
}

export default function AnalyzeUpload() {
    const navigate = useNavigate();
    const { toast } = useToast();
    const [file, setFile] = useState<File | null>(null);
    const [preview, setPreview] = useState<string | null>(null);
    const [sessionFolder, setSessionFolder] = useState<string | null>(null);
    
    const { 
        uploadVideo, 
        startProcessing, 
        status, 
        statusError 
    } = useEmotionAnalysis(sessionFolder);

    const [processingSteps, setProcessingSteps] = useState<ProcessingStep[]>([
        { name: 'Video Preprocessing', status: 'pending' },
        { name: 'Video Analysis', status: 'pending' },
        { name: 'Audio Preprocessing', status: 'pending' },
        { name: 'Audio Analysis', status: 'pending' },
    ]);

    // Update processing steps when status changes
    useEffect(() => {
        if (status?.details) {
            const newSteps = processingSteps.map((step, index) => {
                const stepKey = step.name.toLowerCase().replace(' ', '_');
                const stepStatus = status.details[stepKey];
                
                // Determine the current status
                let newStatus: ProcessingStep['status'];
                if (stepStatus === true) {
                    newStatus = 'completed';
                } else {
                    // Check if this step should be processing
                    const previousStepsCompleted = processingSteps
                        .slice(0, index)
                        .every(s => status.details[s.name.toLowerCase().replace(' ', '_')] === true);
                    
                    if (previousStepsCompleted && !stepStatus) {
                        newStatus = 'processing';
                    } else {
                        newStatus = 'pending';
                    }
                }
                
                return {
                    ...step,
                    status: newStatus
                };
            });
            setProcessingSteps(newSteps);

            // Show error toast if status has error
            if (status.status === 'error' && status.error) {
                toast({
                    title: 'Error',
                    description: status.error,
                    variant: 'destructive',
                });
            }
        }
    }, [status, toast]);

    const onDrop = useCallback((acceptedFiles: File[]) => {
        const selectedFile = acceptedFiles[0];
        if (selectedFile) {
            setFile(selectedFile);
            const previewUrl = URL.createObjectURL(selectedFile);
            setPreview(previewUrl);
        }
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'video/*': ['.mp4', '.mov', '.avi']
        },
        maxFiles: 1
    });

    const handleUpload = async () => {
        if (!file) return;

        try {
            const result = await uploadVideo.mutateAsync(file);
            setSessionFolder(result.session_folder || '');
            toast({
                title: 'Success',
                description: 'Video uploaded successfully. Click "Start Processing" to begin analysis.',
            });
        } catch (error) {
            toast({
                title: 'Error',
                description: error instanceof Error ? error.message : 'Failed to upload video',
                variant: 'destructive',
            });
        }
    };

    const handleStartProcessing = async () => {
        if (!sessionFolder) return;

        try {
            await startProcessing.mutateAsync(sessionFolder);
            toast({
                title: 'Success',
                description: 'Processing started. You can monitor the progress below.',
            });
        } catch (error) {
            toast({
                title: 'Error',
                description: error instanceof Error ? error.message : 'Failed to start processing',
                variant: 'destructive',
            });
        }
    };

    const handleViewResults = () => {
        if (sessionFolder) {
            navigate(`/dashboard?session=${sessionFolder}`);
        }
    };

    const ProcessingStep = ({ step }: { step: ProcessingStep }) => (
        <div className="flex items-center gap-2">
            {step.status === 'completed' && <CheckCircle2 className="w-5 h-5 text-green-500" />}
            {step.status === 'processing' && <Loader2 className="w-5 h-5 animate-spin text-blue-500" />}
            {step.status === 'error' && <AlertCircle className="w-5 h-5 text-red-500" />}
            {step.status === 'pending' && <div className="w-5 h-5 border-2 border-gray-300 rounded-full" />}
            <span className={step.status === 'error' ? 'text-red-500' : ''}>{step.name}</span>
        </div>
    );

    return (
        <div className="container mx-auto px-4 py-8">
            <Card className="p-6">
                <h1 className="text-2xl font-bold mb-6">Upload Video for Analysis</h1>
                
                <div
                    {...getRootProps()}
                    className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors
                        ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-500'}`}
                >
                    <input {...getInputProps()} />
                    <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
                    {isDragActive ? (
                        <p>Drop the video here...</p>
                    ) : (
                        <p>Drag and drop a video file here, or click to select</p>
                    )}
                </div>

                {preview && (
                    <div className="mt-6">
                        <h2 className="text-lg font-semibold mb-2">Preview</h2>
                        <video
                            src={preview}
                            controls
                            className="w-full max-w-2xl mx-auto rounded-lg"
                        />
                    </div>
                )}

                <div className="mt-6 flex gap-4">
                    <Button
                        onClick={handleUpload}
                        disabled={!file || uploadVideo.isPending}
                    >
                        {uploadVideo.isPending ? (
                            <>
                                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                Uploading...
                            </>
                        ) : (
                            <>
                                <Upload className="w-4 h-4 mr-2" />
                                Upload Video
                            </>
                        )}
                    </Button>

                    {sessionFolder && status?.status !== 'completed' && (
                        <Button
                            onClick={handleStartProcessing}
                            disabled={status?.status === 'processing'}
                        >
                            {status?.status === 'processing' ? (
                                <>
                                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                    Processing...
                                </>
                            ) : (
                                <>
                                    <Video className="w-4 h-4 mr-2" />
                                    Start Processing
                                </>
                            )}
                        </Button>
                    )}

                    {status?.status === 'completed' && (
                        <Button
                            onClick={handleViewResults}
                            className="bg-green-600 hover:bg-green-700"
                        >
                            <BarChart className="w-4 h-4 mr-2" />
                            View Results
                        </Button>
                    )}
                </div>

                {status?.status === 'processing' && (
                    <div className="mt-6">
                        <h2 className="text-lg font-semibold mb-4">Processing Steps</h2>
                        <div className="space-y-4">
                            {processingSteps.map((step, index) => (
                                <ProcessingStep key={index} step={step} />
                            ))}
                        </div>
                    </div>
                )}
            </Card>
        </div>
    );
}
