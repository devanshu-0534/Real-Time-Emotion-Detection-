import React, { useState, useRef, useEffect } from 'react';
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Play, Pause, Camera, BarChart } from "lucide-react";
import Header from '@/components/layout/Header';
import Footer from '@/components/layout/Footer';
import { useEmotionAnalysis } from '@/hooks/useEmotionAnalysis';
import { useToast } from '@/hooks/use-toast';
import { useNavigate } from 'react-router-dom';

const AnalyzeLive = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [sessionFolder, setSessionFolder] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const { toast } = useToast();
  const navigate = useNavigate();
  const { saveRecording } = useEmotionAnalysis();

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      chunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
      setHasPermission(true);
    } catch (err) {
      console.error("Error accessing media devices:", err);
      setHasPermission(false);
      toast({
        title: "Error",
        description: "Failed to access camera and microphone",
        variant: "destructive",
      });
    }
  };

  const stopRecording = async () => {
    if (!mediaRecorderRef.current || !streamRef.current) return;

    return new Promise<void>((resolve) => {
      const mediaRecorder = mediaRecorderRef.current!;
      
      mediaRecorder.onstop = async () => {
        const recordedBlob = new Blob(chunksRef.current, { type: 'video/webm' });
        chunksRef.current = [];
        
        try {
          setIsProcessing(true);
          const result = await saveRecording.mutateAsync(recordedBlob);
          setSessionFolder(result.pipeline_results.session_folder);
          toast({
            title: "Analysis Complete",
            description: "Your recording has been analyzed successfully!",
          });
        } catch (error) {
          toast({
            title: "Error",
            description: error instanceof Error ? error.message : "Failed to analyze recording",
            variant: "destructive",
          });
        } finally {
          setIsProcessing(false);
        }
        
        resolve();
      };

      mediaRecorder.stop();
      streamRef.current!.getTracks().forEach(track => track.stop());
      streamRef.current = null;
      setIsRecording(false);
    });
  };

  const toggleRecording = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const viewResults = () => {
    if (sessionFolder) {
      navigate(`/dashboard?session=${sessionFolder}`);
    }
  };

  useEffect(() => {
    // Cleanup function
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-grow py-12 px-4">
        <div className="container mx-auto max-w-5xl">
          <div className="text-center mb-12">
            <h1 className="text-3xl font-bold mb-4">Live Video Sentiment Analysis</h1>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Record yourself to analyze emotions and sentiments
            </p>
          </div>
          
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <Card className="col-span-1 lg:col-span-2 border border-border/50 shadow-sm">
              <CardContent className="p-6">
                <div className="aspect-video bg-black rounded-md overflow-hidden mb-4 relative">
                  {!hasPermission && !isRecording && (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-white">
                      <Camera size={48} className="mb-4 opacity-50" />
                      <p className="text-sm opacity-70">Camera permission required</p>
                    </div>
                  )}
                  <video 
                    ref={videoRef} 
                    autoPlay 
                    playsInline 
                    muted 
                    className="w-full h-full object-cover"
                  />
                </div>
                
                <div className="flex justify-center gap-4">
                  <Button 
                    onClick={toggleRecording}
                    variant={isRecording ? "destructive" : "default"}
                    className="flex items-center gap-2"
                    disabled={isProcessing}
                  >
                    {isRecording ? (
                      <>
                        <Pause size={18} />
                        <span>Stop Recording</span>
                      </>
                    ) : (
                      <>
                        <Play size={18} />
                        <span>Start Recording</span>
                      </>
                    )}
                  </Button>

                  {sessionFolder && (
                    <Button
                      onClick={viewResults}
                      variant="outline"
                      className="flex items-center gap-2"
                    >
                      <BarChart size={18} />
                      <span>View Results</span>
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
            
            <div className="space-y-6">
              <Card className="border border-border/50 shadow-sm">
                <CardContent className="p-6">
                  <h3 className="text-lg font-medium mb-4 flex items-center gap-2">
                    <BarChart size={18} />
                    <span>Status</span>
                  </h3>
                  
                  <div className="text-center py-6 text-muted-foreground">
                    {isRecording && (
                      <p className="text-primary">Recording in progress...</p>
                    )}
                    {isProcessing && (
                      <p className="text-primary">Processing your recording...</p>
                    )}
                    {!isRecording && !isProcessing && !sessionFolder && (
                      <p>Click Start Recording to begin</p>
                    )}
                    {sessionFolder && !isRecording && !isProcessing && (
                      <p className="text-sentiment-positive">Analysis complete! View your results.</p>
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
};

export default AnalyzeLive;
