import React from 'react';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
} from 'recharts';

interface EmotionChartProps {
    data: Record<string, number>;
    title: string;
}

const EmotionChart: React.FC<EmotionChartProps> = ({ data, title }) => {
    const chartData = Object.entries(data).map(([emotion, value]) => ({
        emotion,
        value: Math.round(value * 100),
    }));

    return (
        <div className="w-full h-[300px]">
            <h3 className="text-lg font-medium mb-4">{title}</h3>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="emotion" />
                    <YAxis label={{ value: 'Percentage', angle: -90, position: 'insideLeft' }} />
                    <Tooltip
                        formatter={(value: number) => [`${value}%`, 'Confidence']}
                        labelFormatter={(label) => `Emotion: ${label}`}
                    />
                    <Bar
                        dataKey="value"
                        fill="#8884d8"
                        radius={[4, 4, 0, 0]}
                    />
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

export default EmotionChart; 