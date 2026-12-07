'use client';

import { useEffect, useState } from 'react';
import { Loader2, Search, Brain, FileText } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';

const LOADING_STAGES = [
  { icon: Search, text: 'Searching 9,334 documents...', duration: 200 },
  { icon: FileText, text: 'Found relevant sources...', duration: 500 },
  { icon: Brain, text: 'Analyzing with AI...', duration: 11000 },
];

interface LoadingStateProps {
  stage?: number;
}

export function LoadingState({ stage = 0 }: LoadingStateProps) {
  const [currentStage, setCurrentStage] = useState(0);

  useEffect(() => {
    if (currentStage < LOADING_STAGES.length - 1) {
      const timer = setTimeout(() => {
        setCurrentStage(currentStage + 1);
      }, LOADING_STAGES[currentStage].duration);

      return () => clearTimeout(timer);
    }
  }, [currentStage]);

  const CurrentIcon = LOADING_STAGES[currentStage].icon;

  return (
    <Card className="border-2 border-primary/20">
      <CardContent className="py-8">
        <div className="flex flex-col items-center justify-center space-y-6">
          <div className="relative">
            <div className="absolute inset-0 animate-ping">
              <div className="h-16 w-16 rounded-full bg-primary/20" />
            </div>
            <div className="relative flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
              <CurrentIcon className="h-8 w-8 text-primary animate-pulse" />
            </div>
          </div>

          <div className="text-center space-y-2">
            <p className="text-lg font-medium">
              {LOADING_STAGES[currentStage].text}
            </p>
            <p className="text-sm text-muted-foreground">
              This usually takes 10-15 seconds
            </p>
          </div>

          <div className="w-full max-w-xs space-y-2">
            <div className="h-2 rounded-full bg-muted overflow-hidden">
              <div
                className="h-full bg-primary transition-all duration-500 ease-out"
                style={{
                  width: `${((currentStage + 1) / LOADING_STAGES.length) * 100}%`,
                }}
              />
            </div>
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>Step {currentStage + 1} of {LOADING_STAGES.length}</span>
              <span>{Math.round(((currentStage + 1) / LOADING_STAGES.length) * 100)}%</span>
            </div>
          </div>

          <div className="flex gap-4">
            {LOADING_STAGES.map((stage, index) => {
              const StageIcon = stage.icon;
              return (
                <div
                  key={index}
                  className={`flex flex-col items-center gap-2 transition-opacity ${
                    index <= currentStage ? 'opacity-100' : 'opacity-30'
                  }`}
                >
                  <div
                    className={`flex h-10 w-10 items-center justify-center rounded-full ${
                      index === currentStage
                        ? 'bg-primary text-primary-foreground'
                        : index < currentStage
                        ? 'bg-primary/20 text-primary'
                        : 'bg-muted text-muted-foreground'
                    }`}
                  >
                    <StageIcon className="h-5 w-5" />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export function SimpleLoader() {
  return (
    <div className="flex items-center justify-center py-8">
      <Loader2 className="h-8 w-8 animate-spin text-primary" />
    </div>
  );
}