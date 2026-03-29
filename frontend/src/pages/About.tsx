import React from 'react';
import { Card, CardContent } from "@/components/ui/card";
import Header from '@/components/layout/Header';
import Footer from '@/components/layout/Footer';

const About = () => {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-grow py-12 px-4">
        <div className="container mx-auto max-w-4xl">
          <div className="text-center mb-12">
            <h1 className="text-3xl font-bold mb-4">About VibeCheck</h1>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Advanced video sentiment analysis for understanding emotions and reactions
            </p>
          </div>
          
          <Card className="mb-8 border border-border/50 shadow-sm">
            <CardContent className="p-8">
              <div className="space-y-6">
                <h2 className="text-2xl font-medium">Our Mission</h2>
                <p className="text-muted-foreground">
                  VibeCheck was created to help people understand emotions and sentiments in video content. 
                  We believe that by providing detailed analysis of both visual and audio cues, we can help 
                  individuals and businesses better understand emotional responses and improve communication.
                </p>
                
                <div className="mt-8 mb-8">
                  <video 
                    className="w-full rounded-lg shadow-lg"
                    controls
                    preload="metadata"
                  >
                    <source src="/video/About.mp4" type="video/mp4" />
                    Your browser does not support the video tag.
                  </video>
                </div>
                
                <h2 className="text-2xl font-medium">How It Works</h2>
                <p className="text-muted-foreground">
                  Our platform uses advanced AI algorithms to analyze facial expressions, body language, voice tone, 
                  and speech content. By processing these multiple channels simultaneously, we can provide a comprehensive 
                  understanding of the emotional context in any video.
                </p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-8">
                  <div>
                    <h3 className="text-xl font-medium mb-4">Visual Analysis</h3>
                    <ul className="list-disc pl-5 space-y-2 text-muted-foreground">
                      <li>Facial expression recognition</li>
                      <li>Emotion classification</li>
                      <li>Visual engagement tracking</li>
                      <li>Body language analysis</li>
                      <li>Micro-expression detection</li>
                    </ul>
                  </div>
                  
                  <div>
                    <h3 className="text-xl font-medium mb-4">Audio Analysis</h3>
                    <ul className="list-disc pl-5 space-y-2 text-muted-foreground">
                      <li>Speech tone analysis</li>
                      <li>Verbal sentiment detection</li>
                      <li>Voice pattern recognition</li>
                      <li>Emotional speech markers</li>
                      <li>Language content analysis</li>
                    </ul>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <div className="text-center mt-12 mb-6">
            <h2 className="text-2xl font-bold">Our Technology</h2>
            <p className="text-lg text-muted-foreground mt-2 max-w-2xl mx-auto">
              Powered by cutting-edge artificial intelligence
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <Card className="border border-border/50 shadow-sm">
              <CardContent className="p-6 text-center">
                <div className="h-16 flex items-center justify-center mb-4">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="1.5" className="text-primary" />
                    <path d="M12 6V12L16 14" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" className="text-primary" />
                  </svg>
                </div>
                <h3 className="text-lg font-medium mb-2">Real-Time Processing</h3>
                <p className="text-sm text-muted-foreground">
                  Our algorithms can process and analyze video content in real-time, providing immediate feedback.
                </p>
              </CardContent>
            </Card>
            
            <Card className="border border-border/50 shadow-sm">
              <CardContent className="p-6 text-center">
                <div className="h-16 flex items-center justify-center mb-4">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M20 11H4M20 6H4M20 16H4M20 21H4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" className="text-primary" />
                  </svg>
                </div>
                <h3 className="text-lg font-medium mb-2">Deep Learning Models</h3>
                <p className="text-sm text-muted-foreground">
                  Trained on diverse datasets to accurately recognize emotions across different cultures and contexts.
                </p>
              </CardContent>
            </Card>
            
            <Card className="border border-border/50 shadow-sm">
              <CardContent className="p-6 text-center">
                <div className="h-16 flex items-center justify-center mb-4">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="4" y="4" width="16" height="16" rx="2" stroke="currentColor" strokeWidth="1.5" className="text-primary" />
                    <circle cx="9" cy="9" r="2" stroke="currentColor" strokeWidth="1.5" className="text-primary" />
                    <circle cx="15" cy="9" r="2" stroke="currentColor" strokeWidth="1.5" className="text-primary" />
                    <path d="M7 16C7 14.8954 8.11929 14 9.5 14H14.5C15.8807 14 17 14.8954 17 16" stroke="currentColor" strokeWidth="1.5" className="text-primary" />
                  </svg>
                </div>
                <h3 className="text-lg font-medium mb-2">Multi-Modal Analysis</h3>
                <p className="text-sm text-muted-foreground">
                  Combines visual and audio data for a comprehensive understanding of emotional context.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
};

export default About;
