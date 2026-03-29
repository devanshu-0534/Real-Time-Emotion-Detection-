
import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Camera, Upload, BarChart, Video, Smile, Volume2 } from "lucide-react";

const Features = () => {
  const features = [
    {
      icon: <Camera className="h-10 w-10 text-primary" />,
      title: "Live Video Analysis",
      description: "Analyze emotions and sentiments in real-time using your webcam with our advanced AI technology."
    },
    {
      icon: <Upload className="h-10 w-10 text-primary" />,
      title: "Video Upload",
      description: "Upload pre-recorded videos for detailed sentiment analysis and receive comprehensive reports."
    },
    {
      icon: <BarChart className="h-10 w-10 text-primary" />,
      title: "Detailed Reports",
      description: "Get in-depth analytics with visualizations showing emotional patterns and sentiment trends."
    },
    {
      icon: <Video className="h-10 w-10 text-primary" />,
      title: "Visual Analysis",
      description: "Our AI detects facial expressions and visual cues to determine emotional states throughout the video."
    },
    {
      icon: <Volume2 className="h-10 w-10 text-primary" />,
      title: "Audio Analysis",
      description: "Advanced speech recognition analyzes tone, pitch, and verbal cues to understand emotional context."
    },
    {
      icon: <Smile className="h-10 w-10 text-primary" />,
      title: "Emotion Classification",
      description: "Identify key emotions like joy, anger, surprise, and more with our multi-modal analysis system."
    }
  ];

  return (
    <section className="py-16 bg-secondary/50">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">Comprehensive Sentiment Analysis</h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Our platform offers powerful tools to analyze emotions and sentiments across both video and audio channels.
          </p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <Card key={index} className="border border-border/50 bg-card shadow-sm hover:shadow-md transition-shadow duration-300">
              <CardHeader>
                <div className="mb-4">{feature.icon}</div>
                <CardTitle>{feature.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-foreground/70 text-base">
                  {feature.description}
                </CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
};

export default Features;
