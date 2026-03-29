
import React from 'react';
import { Button } from "@/components/ui/button";
import { Link } from 'react-router-dom';
import { Camera, Upload } from "lucide-react";

const Hero = () => {
  return (
    <section className="relative py-20 overflow-hidden">
      {/* Background decorations */}
      <div className="absolute inset-0 z-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-sentiment-soft-blue/30 rounded-full blur-3xl"></div>
        <div className="absolute top-60 -left-40 w-80 h-80 bg-sentiment-soft-green/20 rounded-full blur-3xl"></div>
      </div>
      
      <div className="container mx-auto px-4 relative z-10">
        <div className="text-center max-w-4xl mx-auto">
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold mb-6 bg-gradient-to-r from-primary to-sentiment-purple bg-clip-text text-transparent animate-fade-in">
            Video Sentiment Analysis Made Simple
          </h1>
          
          <p className="text-lg md:text-xl text-foreground/80 mb-10 max-w-3xl mx-auto animation-delay-200 animate-fade-in">
            Unlock powerful insights from video content with our advanced sentiment analysis platform. 
            Analyze expressions, tone, and language in real-time or from uploaded videos.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 animation-delay-400 animate-fade-in">
            <Link to="/analyze/live">
              <Button size="lg" className="w-full sm:w-auto flex items-center gap-2">
                <Camera size={20} />
                <span>Analyze Live Video</span>
              </Button>
            </Link>
            
            <Link to="/analyze/upload">
              <Button variant="outline" size="lg" className="w-full sm:w-auto flex items-center gap-2">
                <Upload size={20} />
                <span>Upload Video</span>
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Hero;
