
import React from 'react';
import { Card, CardContent } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

const ReportDemo = () => {
  return (
    <section className="py-16 bg-muted">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">Comprehensive Analysis Reports</h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Get detailed insights broken down into visual and audio sentiment analysis
          </p>
        </div>
        
        <Tabs defaultValue="video" className="w-full max-w-4xl mx-auto">
          <TabsList className="grid grid-cols-2 w-[400px] mx-auto mb-8">
            <TabsTrigger value="video">Video Analysis</TabsTrigger>
            <TabsTrigger value="audio">Audio Analysis</TabsTrigger>
          </TabsList>
          
          <TabsContent value="video" className="mt-4">
            <Card className="border border-border/50 bg-card/80 backdrop-blur-sm shadow-md">
              <CardContent className="p-6">
                <h3 className="text-xl font-medium mb-4">Visual Sentiment Analysis</h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div>
                    <div className="aspect-video bg-gray-200 rounded-md mb-4 overflow-hidden">
                      <img 
                        src="https://images.unsplash.com/photo-1649972904349-6e44c42644a7?auto=format&fit=crop&q=80&w=800" 
                        alt="Video analysis demonstration"
                        className="w-full h-full object-cover"
                      />
                    </div>
                  </div>
                  
                  <div>
                    <div className="mb-6">
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">Primary Emotions</h4>
                      <div className="space-y-2">
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Happiness</span>
                            <span className="text-sm font-medium">67%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-positive h-2 rounded-full" style={{ width: '67%' }}></div>
                          </div>
                        </div>
                        
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Neutral</span>
                            <span className="text-sm font-medium">24%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-neutral h-2 rounded-full" style={{ width: '24%' }}></div>
                          </div>
                        </div>
                        
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Surprise</span>
                            <span className="text-sm font-medium">6%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-primary h-2 rounded-full" style={{ width: '6%' }}></div>
                          </div>
                        </div>
                        
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Sadness</span>
                            <span className="text-sm font-medium">3%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-negative h-2 rounded-full" style={{ width: '3%' }}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div>
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">Overall Sentiment</h4>
                      <div className="flex items-center space-x-2">
                        <div className="w-3 h-3 rounded-full bg-sentiment-positive"></div>
                        <span>Positive (78%)</span>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="audio" className="mt-4">
            <Card className="border border-border/50 bg-card/80 backdrop-blur-sm shadow-md">
              <CardContent className="p-6">
                <h3 className="text-xl font-medium mb-4">Audio Sentiment Analysis</h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div>
                    <div className="aspect-video bg-gray-200 rounded-md mb-4 overflow-hidden flex items-center justify-center">
                      <div className="w-full px-6">
                        <div className="flex items-center space-x-1 h-20">
                          {[...Array(40)].map((_, i) => (
                            <div 
                              key={i} 
                              className="flex-1 bg-primary rounded-full"
                              style={{ 
                                height: `${Math.random() * 100}%`, 
                                opacity: Math.random() * 0.5 + 0.5
                              }}
                            ></div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <div className="mb-6">
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">Voice Analysis</h4>
                      <div className="space-y-2">
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Positive Tone</span>
                            <span className="text-sm font-medium">61%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-positive h-2 rounded-full" style={{ width: '61%' }}></div>
                          </div>
                        </div>
                        
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Neutral Tone</span>
                            <span className="text-sm font-medium">32%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-neutral h-2 rounded-full" style={{ width: '32%' }}></div>
                          </div>
                        </div>
                        
                        <div>
                          <div className="flex justify-between mb-1">
                            <span className="text-sm">Negative Tone</span>
                            <span className="text-sm font-medium">7%</span>
                          </div>
                          <div className="w-full bg-muted rounded-full h-2">
                            <div className="bg-sentiment-negative h-2 rounded-full" style={{ width: '7%' }}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div>
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">Speech Content</h4>
                      <div className="space-y-1">
                        <div className="flex items-center space-x-2">
                          <div className="w-3 h-3 rounded-full bg-sentiment-positive"></div>
                          <span>Positive language (58%)</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <div className="w-3 h-3 rounded-full bg-sentiment-neutral"></div>
                          <span>Neutral language (34%)</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <div className="w-3 h-3 rounded-full bg-sentiment-negative"></div>
                          <span>Negative language (8%)</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </section>
  );
};

export default ReportDemo;
