import React from 'react';
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
} from 'recharts';
import { TimelineData } from '@/types/analysis';

interface EmotionTimelineProps {
    data: TimelineData[];
}

const EmotionTimeline: React.FC<EmotionTimelineProps> = ({ data }) => {
    const chartData = data.map(item => ({
        time: item.timestamp.toFixed(1),
        confidence: Math.round(item.confidence * 100),
        emotion: item.emotion,
    }));

    return (
        <div className="w-full h-[300px]">
            <h3 className="text-lg font-medium mb-4">Emotion Timeline</h3>
            <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                        dataKey="time"
                        label={{ value: 'Time (seconds)', position: 'insideBottom', offset: -5 }}
                    />
                    <YAxis 
                        label={{ value: 'Confidence (%)', angle: -90, position: 'insideLeft' }}
                    />
                    <Tooltip
                        formatter={(value: number) => [`${value}%`, 'Confidence']}
                        labelFormatter={(label) => `Time: ${label}s`}
                    />
                    <Line
                        type="monotone"
                        dataKey="confidence"
                        stroke="#8884d8"
                        dot={false}
                    />
                </LineChart>
            </ResponsiveContainer>
        </div>
    );
};

export default EmotionTimeline; 