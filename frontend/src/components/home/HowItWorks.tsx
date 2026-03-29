
import React from 'react';
import { Card, CardContent } from "@/components/ui/card";

const HowItWorks = () => {
  const steps = [
    {
      number: "01",
      title: "Choose Your Input",
      description: "Select between live video analysis using your webcam or upload a pre-recorded video file."
    },
    {
      number: "02",
      title: "Processing",
      description: "Our AI analyzes the video and audio content, detecting emotions and sentiments."
    },
    {
      number: "03",
      title: "Report Generation",
      description: "Comprehensive reports are created for both visual and audio sentiment analysis."
    },
    {
      number: "04",
      title: "Review Insights",
      description: "Explore detailed analytics and visualizations to understand the emotional patterns."
    }
  ];

  return (
    <section className="py-16">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">How It Works</h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Our platform makes sentiment analysis simple and insightful in just a few steps
          </p>
        </div>
        
        <div className="flex flex-col md:flex-row items-stretch gap-6">
          {steps.map((step, index) => (
            <Card key={index} className="flex-1 border border-border/50 bg-card shadow-sm">
              <CardContent className="flex flex-col p-6">
                <span className="text-4xl font-bold text-primary/20 mb-4">{step.number}</span>
                <h3 className="text-xl font-medium mb-2">{step.title}</h3>
                <p className="text-foreground/70 flex-grow">{step.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
};

export default HowItWorks;
