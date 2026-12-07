/**
 * Source Card Component
 */

'use client';

import { useState } from 'react';
import { FileText, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { SourceItem } from '@/lib/api';
import { formatScore, truncateText } from '@/lib/utils';

interface SourceCardProps {
  source: SourceItem;
  index: number;
}

export function SourceCard({ source, index }: SourceCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const displayText = isExpanded ? source.text : truncateText(source.text, 300);

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-3 flex-1">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
              {index}
            </div>
            <div className="flex-1 space-y-2">
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <FileText className="h-4 w-4" />
                {source.ticker} {source.year} 10-K
              </CardTitle>
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="outline" className="text-xs">
                  {source.section}
                </Badge>
                <Badge variant="secondary" className="text-xs">
                  Relevance: {formatScore(source.score)}
                </Badge>
              </div>
            </div>
          </div>
        </div>
      </CardHeader>
      
      <CardContent className="space-y-3">
        <div className="text-sm text-muted-foreground leading-relaxed">
          {displayText}
        </div>

        {source.text.length > 300 && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setIsExpanded(!isExpanded)}
            className="w-full"
          >
            {isExpanded ? (
              <>
                <ChevronUp className="mr-2 h-4 w-4" />
                Show Less
              </>
            ) : (
              <>
                <ChevronDown className="mr-2 h-4 w-4" />
                Show More
              </>
            )}
          </Button>
        )}

        {/* Action buttons */}
        <div className="flex gap-2 pt-2 border-t">
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              navigator.clipboard.writeText(source.text);
            }}
            className="text-xs"
          >
            Copy Text
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              // In a real app, this would link to the actual SEC filing
              window.open(`https://sec.gov/`, '_blank');
            }}
            className="text-xs"
          >
            <ExternalLink className="mr-1 h-3 w-3" />
            View Filing
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}