import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from "@/components/ui/button";
import { BarChart, Video, Play } from "lucide-react";
import VideoModal from '@/components/ui/video-modal';

const Header = () => {
  const [isVideoModalOpen, setIsVideoModalOpen] = useState(false);

  return (
    <header className="w-full px-6 py-4 bg-card/80 backdrop-blur-md border-b sticky top-0 z-50">
      <div className="container mx-auto flex justify-between items-center">
        <Link to="/" className="flex items-center space-x-2">
          <div className="bg-primary rounded-md p-1">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M14 12C14 13.1046 13.1046 14 12 14C10.8954 14 10 13.1046 10 12C10 10.8954 10.8954 10 12 10C13.1046 10 14 10.8954 14 12Z" fill="white" />
              <path fillRule="evenodd" clipRule="evenodd" d="M12 19C15.866 19 19 15.866 19 12C19 8.13401 15.866 5 12 5C8.13401 5 5 8.13401 5 12C5 15.866 8.13401 19 12 19ZM12 17C14.7614 17 17 14.7614 17 12C17 9.23858 14.7614 7 12 7C9.23858 7 7 9.23858 7 12C7 14.7614 9.23858 17 12 17Z" fill="white" />
            </svg>
          </div>
          <span className="text-xl font-bold text-primary">VibeCheck</span>
        </Link>
        
        <nav className="hidden md:flex items-center space-x-8">
          <Link to="/" className="text-foreground/80 hover:text-primary transition-colors">Home</Link>
          <Link to="/analyze" className="text-foreground/80 hover:text-primary transition-colors">Analyze</Link>
          <Link to="/dashboard" className="text-foreground/80 hover:text-primary transition-colors">Dashboard</Link>
          <Link to="/about" className="text-foreground/80 hover:text-primary transition-colors">About</Link>
          <Button 
            variant="outline"
            size="sm"
            className="flex items-center gap-2"
            onClick={() => setIsVideoModalOpen(true)}
          >
            <Play size={16} />
            Watch Demo
          </Button>
        </nav>

        <VideoModal 
          isOpen={isVideoModalOpen}
          onClose={() => setIsVideoModalOpen(false)}
        />
      </div>
    </header>
  );
};

export default Header;
