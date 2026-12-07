/**
 * Query Results Component
 */

'use client';

import { Copy, Share2, Check, Zap } from 'lucide-react';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { QueryResponse } from '@/lib/api';
import { formatTime } from '@/lib/utils';
import { SourceCard } from './SourceCard';
import ReactMarkdown from 'react-markdown';

interface QueryResultsProps {
  response: QueryResponse;
  question: string;
  onNewQuery: () => void;
}

export function QueryResults({ response, question, onNewQuery }: QueryResultsProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(response.answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleShare = async () => {
    if (navigator.share) {
      await navigator.share({
        title: 'FilingNectar Query',
        text: `Q: ${question}\n\nA: ${response.answer}`,
      });
    }
  };

  const isCached = response.total_time_ms < 100;

  return (
    <div className="w-full max-w-5xl mx-auto space-y-6">
      {/* Question */}
      <Card className="border-l-4 border-l-primary">
        <CardHeader className="pb-3">
          <CardTitle className="text-lg font-medium text-muted-foreground">
            Question
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-xl font-semibold">{question}</p>
        </CardContent>
      </Card>

      {/* Answer */}
      <Card className="border-2 border-primary/20">
        <CardHeader>
          <div className="flex items-start justify-between gap-4">
            <CardTitle className="text-xl flex items-center gap-2">
              💬 Answer
            </CardTitle>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handleCopy}
                className="gap-2"
              >
                {copied ? (
                  <>
                    <Check className="h-4 w-4" />
                    Copied!
                  </>
                ) : (
                  <>
                    <Copy className="h-4 w-4" />
                    Copy
                  </>
                )}
              </Button>
              {navigator.share && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleShare}
                  className="gap-2"
                >
                  <Share2 className="h-4 w-4" />
                  Share
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="prose prose-sm max-w-none text-foreground">
            <ReactMarkdown
              components={{
                p: ({ children }) => <p className="mb-4 leading-relaxed">{children}</p>,
                ul: ({ children }) => <ul className="mb-4 ml-6 list-disc">{children}</ul>,
                ol: ({ children }) => <ol className="mb-4 ml-6 list-decimal">{children}</ol>,
                li: ({ children }) => <li className="mb-2">{children}</li>,
                strong: ({ children }) => <strong className="font-semibold text-foreground">{children}</strong>,
              }}
            >
              {response.answer}
            </ReactMarkdown>
          </div>

          <Separator />

          {/* Metadata */}
          <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              {isCached ? (
                <>
                  <Zap className="h-4 w-4 text-amber-500" />
                  <span className="text-amber-600 font-medium">
                    Instant (cached)
                  </span>
                </>
              ) : (
                <>
                  ⚡ {formatTime(response.total_time_ms)}
                </>
              )}
            </div>
            <span>•</span>
            <span>{response.sources.length} sources</span>
            <span>•</span>
            <span>{response.model}</span>
            {!isCached && (
              <>
                <span>•</span>
                <span className="text-xs">
                  Retrieval: {formatTime(response.retrieval_time_ms)} | 
                  Generation: {formatTime(response.generation_time_ms)}
                </span>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Sources */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-xl font-semibold flex items-center gap-2">
            📚 Sources ({response.sources.length})
          </h3>
          <Badge variant="secondary">
            From {new Set(response.sources.map(s => s.ticker)).size} companies
          </Badge>
        </div>
        
        <div className="grid gap-4">
          {response.sources.map((source, index) => (
            <SourceCard key={source.id} source={source} index={index + 1} />
          ))}
        </div>
      </div>

      {/* New Query Button */}
      <div className="flex justify-center pt-4">
        <Button onClick={onNewQuery} size="lg" className="gap-2">
          Ask Another Question
        </Button>
      </div>
    </div>
  );
}